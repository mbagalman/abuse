"""Pure conversational state machine for SPEC-001 through SPEC-007."""

from __future__ import annotations

import random
from dataclasses import dataclass, field, replace

from abuse import discoveries, fake_shell, intents, moods, responses, scoring
from abuse.discoveries import Achievement
from abuse.intents import (
    is_distress_input,
    is_exit_help_request,
    is_grief_input,
    normalize_input,
)

MAX_INPUT_LENGTH = 500
CALLBACK_MIN_GAP = 3
CALLBACK_COOLDOWN = 3


@dataclass(frozen=True)
class TurnResult:
    """Structured result returned by the engine for each turn."""

    message: str
    category: str
    score_delta: int = 0
    should_exit: bool = False
    delivery: str | None = None


@dataclass
class SessionMemory:
    """Controlled structured memory (never stores arbitrary raw user text)."""

    appliance_type: str | None = None
    appliance_mentions: int = 0
    appliance_first_turn: int | None = None
    appliance_last_turn: int | None = None
    appliance_climax_reached: bool = False
    retired_appliances: set[str] = field(default_factory=set)
    appliance_grudges: set[str] = field(default_factory=set)
    read_events: set[str] = field(default_factory=set)
    silent_turns: int = 0
    event_turns: dict[str, int] = field(default_factory=dict)
    last_intent: str | None = None
    last_bot_cue: str | None = None
    consecutive_repeat_count: int = 0
    callbacks_fired: set[str] = field(default_factory=set)
    last_callback_turn: int | None = None
    last_hint_turn: int | None = None
    breakfast_wait_turns: int | None = None
    jokes_told: int = 0


@dataclass
class SessionState:
    """Mutable state tracked across a single CLI session."""

    turn_count: int = 0
    score: int = 0
    exit_attempts: int = 0
    last_non_empty_input: str | None = None
    in_support_mode: bool = False
    in_fake_shell: bool = False
    fake_shell_cwd: tuple[str, ...] = ()
    fake_shell_used: bool = False
    fake_shell_mood_file: str | None = None
    unknown_commands: int = 0
    script_jabs: int = 0
    flustered_count: int = 0
    mood: str = "Smug"
    low_effort_streak: int = 0
    last_turn_provocation: bool = False
    neutral_turn_streak: int = 0
    credited_topics: set[str] = field(default_factory=set)
    credited_bonuses: set[str] = field(default_factory=set)
    achievements: list[Achievement] = field(default_factory=list)
    fake_shell_ledger: str | None = None
    last_event_id: str | None = None
    last_response_indices: dict[str, int] = field(default_factory=dict)
    shuffle_bags: dict[str, list[int]] = field(default_factory=dict)
    memory: SessionMemory = field(default_factory=SessionMemory)


class Engine:
    """Deterministic conversational engine for SPEC-001 through SPEC-007."""

    def __init__(self, rng: random.Random | None = None) -> None:
        self._rng = rng if rng is not None else random.Random()
        self.state = SessionState()

    def _pick(self, category: str, pool: tuple[str, ...]) -> str:
        """Draw from a per-category shuffle bag with boundary-repeat protection."""
        if not pool:
            raise ValueError(f"Response pool for category {category!r} is empty.")
        if len(pool) == 1:
            self.state.last_response_indices[category] = 0
            return pool[0]

        bag = self.state.shuffle_bags.get(category)
        if not bag:
            bag = list(range(len(pool)))
            self._rng.shuffle(bag)
            last_idx = self.state.last_response_indices.get(category)
            if last_idx is not None and bag[-1] == last_idx:
                bag[0], bag[-1] = bag[-1], bag[0]
            self.state.shuffle_bags[category] = bag

        chosen = bag.pop()
        self.state.last_response_indices[category] = chosen
        return pool[chosen]

    def _pick_low_effort(self, mood: str, category: str, pool: tuple[str, ...]) -> str:
        """Answer a low-effort turn, letting boredom show once it sets in."""
        if mood == "Bored":
            return self._pick("bored", responses.BORED_LINES)
        return self._pick(category, pool)

    def opening(self) -> TurnResult:
        """Return the opening jab without incrementing turn_count."""
        return TurnResult(
            message=self._pick("opening", responses.OPENING_LINES),
            category="opening",
            score_delta=0,
            should_exit=False,
        )

    def format_summary(self) -> str:
        """Return a concise session summary string."""
        return scoring.summary(self.state)

    @property
    def prompt(self) -> str:
        """Return the active CLI prompt (normal `> ` or simulated PowerShell)."""
        if self.state.in_fake_shell:
            return fake_shell.format_prompt(self.state.fake_shell_cwd)
        return "> "

    def shell_completions(self, line: str) -> tuple[str, ...]:
        """Offer names for the live fake prompt without resolving a turn."""
        if not self.state.in_fake_shell or len(line) > MAX_INPUT_LENGTH:
            return ()
        return fake_shell.completions(
            line, self.state.fake_shell_cwd, self._shell_records(), self.state.fake_shell_ledger
        )

    def _shell_records(self) -> set[str]:
        """Expose only authored event keys and fixed mood file key to the simulation."""
        mem = self.state.memory
        records = mem.appliance_grudges | mem.event_turns.keys()
        if mem.silent_turns >= 2:
            records.add("silence")
        if self.state.exit_attempts >= 2:
            records.add("escape")
        if self.state.fake_shell_mood_file is not None:
            records.add(self.state.fake_shell_mood_file)
        # The impressed mood lasts one reply, so remember that it happened rather than
        # requiring the player to type `exit` at exactly the right moment.
        if {Achievement.CROSS_EXAMINATION, Achievement.GOOD_LISTENER} & set(self.state.achievements):
            records.add("mood_impressed")
        return records

    def _leave_fake_shell(self) -> None:
        self.state.in_fake_shell = False
        self.state.fake_shell_cwd = ()
        self.state.fake_shell_mood_file = None
        self.state.fake_shell_ledger = None

    def _enter_support_mode(self) -> None:
        """Enter support mode, reset mood/streaks, drop pending jokes, ledger, and fake shell."""
        self.state.in_support_mode = True
        self._leave_fake_shell()
        self.state.mood = "Smug"
        moods.interrupt(self.state)
        self.state.last_non_empty_input = None
        # Earned titles are kept: support only suspends them (no report or special farewell).
        old = self.state.memory
        self.state.memory = SessionMemory(
            retired_appliances=old.retired_appliances,
            callbacks_fired=old.callbacks_fired,
        )

    def _handle_safety_or_support(self, normalized: str) -> TurnResult | None:
        """Handle crisis/grief detection and sticky support-mode turns."""
        if is_distress_input(normalized):
            first_trigger = not self.state.in_support_mode
            self._enter_support_mode()
            self.state.last_event_id = "safety_support"
            message = (
                responses.SUPPORT_INITIAL_MESSAGE
                if first_trigger
                else responses.SUPPORT_FOLLOWUP_MESSAGE
            )
            return TurnResult(message=message, category="safety_support")

        if is_grief_input(normalized):
            self._enter_support_mode()
            self.state.last_event_id = "safety_grief"
            return TurnResult(message=responses.SUPPORT_GRIEF_MESSAGE, category="safety_grief")

        if not self.state.in_support_mode:
            return None

        if intents.is_real_exit(normalized):
            self.state.last_event_id = "real_exit"
            return TurnResult(
                message=responses.SUPPORT_EXIT_MESSAGE,
                category="real_exit",
                should_exit=True,
            )
        if intents.is_command(normalized, "resume"):
            self.state.in_support_mode = False
            self.state.last_event_id = "support_resume"
            return TurnResult(
                message=responses.SUPPORT_RESUME_MESSAGE,
                category="support_resume",
            )
        self.state.last_event_id = "safety_support"
        return TurnResult(
            message=responses.SUPPORT_FOLLOWUP_MESSAGE,
            category="safety_support",
        )

    def _handle_exit_controls(self, normalized: str) -> TurnResult | None:
        """Handle real exit, explicit exit help, and standard exit/quit attempts."""
        mem = self.state.memory

        if intents.is_real_exit(normalized):
            moods.interrupt(self.state)
            self.state.last_event_id = "real_exit"
            parting = discoveries.farewell_for(self.state.achievements)
            if parting is None and "day_worth_it" in mem.event_turns:
                parting = responses.DAY_FAREWELL
            if parting is None:
                parting = self._pick("real_exit", responses.REAL_EXIT_LINES)
            return TurnResult(
                message=f"{parting}\n{self.format_summary()}",
                category="real_exit",
                should_exit=True,
            )

        asked_for_help = intents.is_command(normalized, "help") or intents.is_command(normalized, "get-help")
        if asked_for_help or is_exit_help_request(normalized):
            mem.last_intent = None
            self.state.turn_count += 1
            if not self.state.in_fake_shell:
                self.state.last_non_empty_input = normalized
            mem.consecutive_repeat_count = 0
            mem.last_bot_cue = None
            moods.interrupt(self.state)
            self.state.last_event_id = "exit_help"
            if asked_for_help and self.state.in_fake_shell:
                return TurnResult(message=fake_shell.FAKE_SHELL_HELP, category="fake_shell")
            return TurnResult(
                message=self._pick("exit_help", responses.EXIT_HELP_LINES),
                category="exit_help",
            )

        if intents.is_exit_command(normalized):
            mem.last_intent = None
            self.state.turn_count += 1
            self.state.exit_attempts += 1
            if not self.state.in_fake_shell:
                self.state.last_non_empty_input = normalized
            mem.consecutive_repeat_count = 0
            mem.last_bot_cue = None
            mem.event_turns["exit_attempt"] = self.state.turn_count
            moods.interrupt(self.state)
            self.state.last_event_id = "exit_attempt"

            was_in_shell = self.state.in_fake_shell
            self._leave_fake_shell()
            bored_turn = mem.event_turns.get("bored")

            # Second ordinary exit attempt shifts mood to Annoyed (never overrides reveal/stall/help).
            if self.state.exit_attempts == 2:
                self.state.mood = "Annoyed"

            # 3rd+ exit attempt ALWAYS reveals mandatory exit instructions.
            if self.state.exit_attempts >= 3:
                msg = self._pick("exit_discovery", responses.EXIT_DISCOVERY_LINES)
            elif was_in_shell:
                stall = self._pick("exit_attempt", responses.EXIT_ATTEMPT_LINES)
                msg = f"{fake_shell.FAKE_SHELL_EXIT_MOCK}\n{stall}"
            elif (
                bored_turn is not None
                and (self.state.turn_count - bored_turn) <= 2
                and "bored_exit" not in mem.callbacks_fired
            ):
                mem.callbacks_fired.add("bored_exit")
                mem.last_callback_turn = self.state.turn_count
                msg = responses.EXIT_BORED_CALLBACK_LINE
                mem.last_bot_cue = "bored_exit"
            elif not self.state.fake_shell_used:
                self.state.in_fake_shell = True
                self.state.fake_shell_used = True
                self.state.fake_shell_mood_file = fake_shell.mood_file_key(self.state.mood)
                self.state.fake_shell_ledger = (
                    discoveries.render_ledger(self.state.achievements)
                    if self.state.achievements
                    else None
                )
                msg = fake_shell.FAKE_SHELL_FAREWELL
            else:
                msg = self._pick("exit_attempt", responses.EXIT_ATTEMPT_LINES)
            return TurnResult(message=msg, category="exit_attempt")

        return None

    def _handle_empty_and_long(self, raw_text: str, normalized: str) -> TurnResult | None:
        """Handle empty input (with Vista pause cue) and oversized input (> 500 chars)."""
        mem = self.state.memory

        if normalized == "":
            self.state.turn_count += 1
            mem.silent_turns += 1
            mem.last_intent = None
            cue, mem.last_bot_cue = mem.last_bot_cue, None
            if cue == "need_a_second":
                delta = scoring.award(self.state, "vista_pause")
                moods.advance(self.state, "vista_pause")
                return TurnResult(
                    message=responses.VISTA_EMPTY_FOLLOWUP,
                    category="empty",
                    score_delta=delta,
                )
            mood = moods.advance(self.state, "empty")
            return TurnResult(
                message=self._pick_low_effort(mood, "empty", responses.EMPTY_LINES),
                category="empty",
            )

        if len(raw_text) > MAX_INPUT_LENGTH:
            self.state.turn_count += 1
            mem.last_intent = None
            mem.last_bot_cue = None
            moods.interrupt(self.state)
            self.state.last_event_id = "long_input"
            return TurnResult(
                message=self._pick("long_input", responses.LONG_INPUT_LINES),
                category="long_input",
            )

        return None

    def _handle_appliance(
        self,
        appliance: str,
        normalized: str,
        shouted: bool,
        *,
        literal_repeat: bool = False,
    ) -> TurnResult:
        """Handle thematic appliance mentions with escalating payoff and retirement."""
        mem = self.state.memory
        turn = self.state.turn_count + 1
        mem.appliance_grudges.add(appliance)

        already_retired = appliance in mem.retired_appliances
        if mem.appliance_type == appliance:
            mem.appliance_mentions += 1
        else:
            mem.appliance_type = appliance
            mem.appliance_mentions = 1
            mem.appliance_first_turn = turn
            mem.appliance_climax_reached = already_retired
        mem.appliance_last_turn = turn

        escalating = not mem.appliance_climax_reached
        seq = responses.APPLIANCE_SEQUENCES[appliance]
        cue = None
        if mem.appliance_climax_reached:
            msg = seq[4]
        elif mem.appliance_mentions == 1:
            msg = seq[0]
        elif mem.appliance_mentions == 2:
            msg = seq[1]
        elif mem.appliance_mentions == 3:
            msg = seq[2]
        else:
            msg = seq[3]
            mem.appliance_climax_reached = True
            mem.retired_appliances.add(appliance)
            if appliance in {"toaster", "calculator"}:
                cue = appliance

        if shouted and not mem.appliance_climax_reached:
            msg = f"{responses.SHOUT_PREFIX}{msg}"

        topic = None if literal_repeat else f"appliance:{appliance}"
        delta = scoring.award(self.state, topic)
        moods.advance(self.state, f"appliance:{appliance}", shouted=shouted, retired=not escalating)
        return self._commit_turn(normalized, "intent_appliance", msg, delta, cue)

    def _handle_literal_repeat(self, normalized: str, shouted: bool) -> TurnResult | None:
        """Handle literal repetition (unless thematic appliance escalation is still active)."""
        # A repeated self-insult must not get "Yes. We've established that."
        if normalized != self.state.last_non_empty_input or intents.is_self_deprecation(normalized):
            self.state.memory.consecutive_repeat_count = 0
            return None

        # Let active thematic appliance gag escalate to climax even on literal repeats (0 pts).
        appliance = intents.detect_appliance(normalized)
        if appliance is not None and not self.state.memory.appliance_climax_reached:
            return self._handle_appliance(appliance, normalized, shouted, literal_repeat=True)

        mem = self.state.memory
        self.state.turn_count += 1
        mem.consecutive_repeat_count += 1
        mem.last_bot_cue = None
        mem.last_intent = None
        moods.advance(self.state, "repeat", shouted=shouted)
        idx = mem.consecutive_repeat_count - 1
        return TurnResult(
            message=(
                responses.REPEAT_ESCALATION_LINES[idx]
                if idx < len(responses.REPEAT_ESCALATION_LINES)
                else self._pick("repeat_late", responses.REPEAT_LATE)
            ),
            category="repeat",
            score_delta=0,
        )

    def _callback_allowed(self, key: str, event_turn: int | None) -> bool:
        """Check callback gap, cooldown, and one-time-per-session rules."""
        mem = self.state.memory
        if event_turn is None or key in mem.callbacks_fired:
            return False
        next_turn = self.state.turn_count + 1
        if (next_turn - event_turn) < CALLBACK_MIN_GAP:
            return False
        return mem.last_callback_turn is None or next_turn - mem.last_callback_turn >= CALLBACK_COOLDOWN

    def _maybe_intent_callback(self, intent: str, text: str) -> str | None:
        """Only spend a callback when its wording actually fits the question."""
        mem = self.state.memory
        appliance = mem.appliance_type
        prompt = text.strip(" .!?")

        def use(key: str, line: str) -> str:
            mem.callbacks_fired.add(key)
            mem.last_callback_turn = self.state.turn_count + 1
            return line

        if appliance and mem.appliance_climax_reached:
            key = f"appliance_delayed_{appliance}"
            if (
                not (appliance == "toaster" and mem.breakfast_wait_turns is not None)
                and prompt in {"are you still there", "still there", "you there"}
                and self._callback_allowed(key, mem.appliance_last_turn)
            ):
                return use(key, responses.APPLIANCE_CLIMAX_DELAYED_CALLBACKS[appliance])

        if appliance and not mem.appliance_climax_reached:
            key = f"appliance_{appliance}"
            if self._callback_allowed(key, mem.appliance_first_turn):
                if appliance == "toaster" and intents.is_two_plus_two(text):
                    return use(key, responses.CUE_LINES["toast_math"])
                if intent == "intent_purpose" and "want" in text:
                    if appliance == "toaster":
                        mem.last_bot_cue = "requested_apology"
                    return use(key, responses.APPLIANCE_CALLBACKS[appliance])

        if intent == "intent_purpose" and "want" in text and self._callback_allowed(
            "shout", mem.event_turns.get("shout")
        ):
            return use("shout", responses.CUE_LINES["quiet"])
        returning = prompt in {"i'm still here", "i'm back", "i stayed"}
        if (intent == "intent_compliment" or returning) and self._callback_allowed(
            "exit_attempt", mem.event_turns.get("exit_attempt")
        ):
            return use("exit_attempt", responses.MEMORY_CALLBACKS["exit_attempt"])
        if intent == "intent_insult" and self._callback_allowed("compliment", mem.event_turns.get("compliment")):
            return use("compliment", responses.MEMORY_CALLBACKS["compliment"])
        # An immediate answer to the challenge shares the delayed callback's single use.
        if prompt in {
            "can i appeal", "i demand a recount", "i want a recount", "can i have a recount",
            "i want a second opinion", "can i get a second opinion",
        } and "referee_recount" not in mem.callbacks_fired and (
            mem.event_turns.get("audit_disagree") == self.state.turn_count
            or self._callback_allowed("referee_recount", mem.event_turns.get("referee_admitted"))
        ):
            return use("referee_recount", responses.MEMORY_CALLBACKS["referee_recount"])
        return None

    def _hint(self, intent: str, text: str) -> str | None:
        """Offer a clue only in spare dialogue, never over a setup or a payoff."""
        mem = self.state.memory
        turn = self.state.turn_count + 1
        if mem.last_hint_turn is not None and turn - mem.last_hint_turn < CALLBACK_COOLDOWN:
            return None

        titles = self.state.achievements
        prompt = text.strip(" .!?")
        key = None
        if intent == "intent_nostalgia" and Achievement.TIME_TRAVELER not in titles:
            if "basic" in prompt:
                key = "basic"
            elif "atari" in prompt:
                key = "atari"
        elif prompt in {"what can you do", "what else can you do"}:
            key = "grudge"
        elif titles and not self.state.in_fake_shell:
            idle = intent == "fallback" and self.state.mood == "Smug"
            impressed = Achievement.CROSS_EXAMINATION in titles or Achievement.GOOD_LISTENER in titles
            if impressed and not self.state.fake_shell_used and (
                prompt in {"what are you hiding", "any secrets"}
                or (idle and "hint_ledger" in mem.callbacks_fired)
            ):
                key = "private"
            elif idle or prompt in {"what did i win", "what's my score", "how am i doing"}:
                key = "ledger"

        if key is None or f"hint_{key}" in mem.callbacks_fired:
            return None
        mem.callbacks_fired.add(f"hint_{key}")
        mem.last_hint_turn = turn
        return responses.HINTS[key]

    def _commit_turn(
        self,
        text: str,
        category: str,
        message: str,
        score_delta: int,
        cue: str | None = None,
        *,
        delivery: str | None = None,
    ) -> TurnResult:
        """Record an ordinary turn after the scoring decision."""
        self.state.turn_count += 1
        # Escalating appliance gags and self-directed remarks bypass the usual repeat handler.
        repeated = text == self.state.last_non_empty_input
        # Even a conversational line at a simulated prompt may contain private arguments.
        if not self.state.in_fake_shell:
            self.state.last_non_empty_input = text
        mem = self.state.memory
        mem.last_intent = category
        mem.last_bot_cue = cue
        if category in {"intent_insult", "intent_apology", "intent_compliment"}:
            mem.event_turns[category.removeprefix("intent_")] = self.state.turn_count
            if category == "intent_insult" and "ceasefire_accepted" in mem.event_turns:
                del mem.event_turns["ceasefire_accepted"]
                mem.event_turns["ceasefire_broken"] = self.state.turn_count
        elif category == "intent_dismissal" and intents.mentions_boredom(text):
            mem.event_turns["bored"] = self.state.turn_count
        elif category == "intent_ai_tech" and intents.calls_it_a_script(text):
            mem.event_turns["script"] = self.state.turn_count
        if (
            mem.breakfast_wait_turns is not None
            and not repeated
            and (category.startswith("intent_") or category in {"fallback", "confession_callback", "shell_discovery"})
        ):
            mem.breakfast_wait_turns += 1
        return TurnResult(
            message=message,
            category=category,
            score_delta=score_delta,
            delivery=delivery,
        )

    def _handle_followup(self, reply: str, normalized: str, shouted: bool) -> TurnResult:
        """Handle immediate cue follow-ups with SPEC-004 bonus scoring and moods."""
        cue_map: dict[str, str | None] = {
            "company": "company",
            "toast_order": "toast_order",
            "atari_friend": "atari_friend",
            "branch_rebuttal": "branching_denial",
            "ceasefire_competitive": "ceasefire_competitive",
            "day_any": "day_any",
            "audit_me": "audit_me",
        }
        next_cue = cue_map.get(reply)
        prev_cue = self.state.memory.last_bot_cue

        delta = scoring.followup(self.state, reply)
        moods.advance(self.state, f"followup:{reply}", shouted=shouted, delta=delta)
        delivery: str | None = None
        if reply == "branch_contradiction" and delta == 5:
            if discoveries.unlock(self.state, Achievement.CROSS_EXAMINATION):
                delivery = "pause_cross_examination"
        elif reply == "sincere" and delta == 3:
            if discoveries.unlock(self.state, Achievement.GOOD_LISTENER):
                delivery = "pause_good_listener"
        elif reply == "welcome" and delta == 1:
            delivery = "pause_welcome"
        if reply == "branch_rebuttal":
            # If they miss the final move, reopen on the next distinct jab.
            self.state.script_jabs = 0
            if not delta:
                return self._commit_turn(normalized, "intent_followup", responses.RETRY_DENIAL, delta, next_cue)
        combined = reply == "toast_order" and "with butter" in normalized
        starts_breakfast = (
            combined or (reply == "butter" and prev_cue == "toast_order")
        ) and Achievement.BREAKFAST_CLUB not in self.state.achievements
        message = responses.CUE_LINES[reply]
        if starts_breakfast:
            next_cue = None
            if combined:
                message = responses.BUTTERED_ORDER
            message = f"{message} {discoveries.BREAKFAST_HINT}"
        result = self._commit_turn(
            normalized, "intent_followup", message, delta, next_cue, delivery=delivery
        )
        events = self.state.memory.event_turns
        if reply == "ceasefire_competitive":
            events.pop("ceasefire_broken", None)
            events["ceasefire_accepted"] = self.state.turn_count
        elif reply == "audit_me":
            events["referee_admitted"] = self.state.turn_count
        elif reply in {"audit_disagree", "day_worth_it"}:
            events[reply] = self.state.turn_count
        # The order itself never advances the wait.
        if starts_breakfast:
            self.state.memory.breakfast_wait_turns = 0
        return result

    def _offers_contradiction(self, normalized: str) -> bool:
        """Open the if-statement joke on every other script jab until the player finishes it."""
        if not intents.calls_it_a_script(normalized) or "branch_contradiction" in self.state.credited_bonuses:
            return False
        self.state.script_jabs += 1
        return self.state.script_jabs % 2 == 1

    def _handle_intent(self, intent: str, normalized: str, shouted: bool, *, encore: bool = False) -> TurnResult:
        """Handle recognized intents, multi-turn combos, mood voice, and callbacks."""
        mem = self.state.memory
        if intent == "intent_appliance":
            appliance = intents.detect_appliance(normalized)
            assert appliance is not None
            return self._handle_appliance(appliance, normalized, shouted)

        if intent == "intent_apology":
            if mem.last_bot_cue == "requested_apology":
                delta = scoring.award(self.state, intent)
                moods.advance(self.state, intent, shouted=shouted)
                return self._commit_turn(normalized, intent, responses.CUE_LINES["apology_accepted"], delta)
            if mem.last_bot_cue == "insult_apology_1":
                delta = scoring.award(self.state, intent)
                moods.advance(self.state, intent, shouted=shouted)
                return self._commit_turn(normalized, intent, responses.INSULT_APOLOGY_STEP_2, delta)
            if mem.last_intent == "intent_insult":
                delta = scoring.award(self.state, intent)
                moods.advance(self.state, intent, shouted=shouted)
                return self._commit_turn(
                    normalized, intent, responses.INSULT_APOLOGY_STEP_1, delta, "insult_apology_1"
                )

        prefix = responses.SHOUT_PREFIX if shouted else ""
        if intent == "intent_nostalgia":
            if intents.mentions_vista(normalized):
                mem.event_turns["vista"] = self.state.turn_count + 1
                delta = scoring.award(self.state, intent)
                moods.advance(self.state, "vista", shouted=shouted)
                return self._commit_turn(
                    normalized, intent, prefix + responses.VISTA_RESPONSE, delta, "need_a_second"
                )
            if intents.owned_atari(normalized):
                delta = scoring.award(self.state, intent)
                moods.advance(self.state, "atari_owned", shouted=shouted)
                return self._commit_turn(
                    normalized, intent, responses.CUE_LINES["atari_model"], delta, "atari_model"
                )

        # Compute score & mood for the intent before picking mood-colored voice lines.
        delta = scoring.award(self.state, intent)
        is_jab = intent == "intent_ai_tech" and intents.is_ai_jab(normalized)
        before = self.state.mood
        mood = moods.advance(self.state, intent, shouted=shouted, ai_jab=is_jab)
        voice = moods.voice(before, mood, intent)

        if intent in responses.EXCHANGE_OPENERS:
            if intent == "intent_day" and before == "Suspicious":
                return self._commit_turn(normalized, intent, prefix + responses.DAY_SUSPICIOUS_OPENER, delta, "survey")
            return self._commit_turn(normalized, intent, prefix + responses.EXCHANGE_OPENERS[intent], delta, intent)

        topic = intents.relationship_topic(normalized)
        mem.last_bot_cue = "skeptical" if topic == "affection" else None
        msg = None
        if (
            topic == "friendship"
            and normalized.strip(" .!?") == "are we still friends"
            and before != "Reluctantly impressed"
            and self._callback_allowed("peace_treaty", mem.event_turns.get("ceasefire_broken"))
        ):
            mem.callbacks_fired.add("peace_treaty")
            mem.last_callback_turn = self.state.turn_count + 1
            msg = responses.MEMORY_CALLBACKS["peace_treaty"]
        if msg is None:
            msg = responses.PERSONAL_REPLIES[topic].get(before) if topic else None
            if topic == "missing" and before == "Smug":
                mem.last_bot_cue = "return_time"
        if msg is None:
            msg = self._maybe_intent_callback(intent, normalized) or self._hint(intent, normalized)
        delivery: str | None = None
        if msg is None:
            if intent == "intent_surrender":
                msg = self._pick(f"mood_surrender:{voice}", responses.MOOD_SURRENDER_POOLS[voice])
            elif intent == "intent_insult":
                msg = self._pick(f"mood_challenge:{voice}", responses.MOOD_CHALLENGE_POOLS[voice])
                # Earlier appliance or rebuttal transitions don't spend the renderer's one glitch.
                if before != "Flustered" and mood == "Flustered":
                    delivery = "glitch_flustered"
            elif is_jab and self._offers_contradiction(normalized):
                msg = responses.BRANCHING_LINE
            else:
                pool = intents.response_pool(intent, normalized, self.state.turn_count)
                if encore or pool in {"intent_question_joke", "intent_question_joke_late"}:
                    mem.last_bot_cue = "joke"
                    if mem.jokes_told >= 1:
                        pool = "intent_question_joke_repeat"
                    mem.jokes_told += 1
                msg = self._pick(pool, responses.INTENT_POOLS[pool])

            if msg in {responses.SUSPICIOUS_LINE, responses.SUSPICIOUS_ALT_LINE}:
                mem.last_bot_cue = "suspicious"
            elif intent == "intent_compliment":
                mem.last_bot_cue = "skeptical"
            elif msg == responses.LEAVING_LINE:
                mem.last_bot_cue = "leaving"
            elif msg == responses.BRANCHING_LINE:
                mem.last_bot_cue = "branching_claim"

        return self._commit_turn(
            normalized, intent, prefix + msg, delta, mem.last_bot_cue, delivery=delivery
        )

    def respond(self, raw_text: str) -> TurnResult:
        """Evaluate raw_text strictly according to SPEC-001 through SPEC-007 precedence."""
        normalized = normalize_input(raw_text)

        # 1. Safety & sticky support mode
        if (res := self._handle_safety_or_support(normalized)) is not None:
            return res

        # 2-4. Real exit, explicit exit help, standard exit attempts
        if (res := self._handle_exit_controls(normalized)) is not None:
            return res

        if self.state.in_fake_shell:
            return self._handle_fake_shell(raw_text, normalized)
        return self._converse(raw_text, normalized)

    def _handle_fake_shell(self, raw_text: str, normalized: str) -> TurnResult:
        """Run a simulated command, or drop the prank if the player wants to talk."""
        route = None
        if len(raw_text) <= MAX_INPUT_LENGTH:
            mem = self.state.memory
            if "confession" in mem.read_events and intents.confession_reply(
                normalized, immediate=mem.last_bot_cue == "confession"
            ):
                route = ("chat", None)
            else:
                route = fake_shell.conversation_route(normalized)
        if route:
            action, discovery = route
            if action == "return":
                self.state.turn_count += 1
                moods.interrupt(self.state)
                self.state.last_event_id = "shell_return_nav"
                # The private file deliberately allows an answer after leaving the shell.
                if self.state.memory.last_bot_cue == "pretend":
                    self.state.memory.last_bot_cue = None
                msg = self._pick("fake_shell_return", fake_shell.FAKE_SHELL_RETURN_LINES)
                result = TurnResult(message=msg, category="fake_shell")
            elif discovery is not None:
                delta = scoring.award(self.state, "shell_discovery")
                moods.advance(self.state, "shell_discovery", delta=delta)
                if delta == 5:
                    discoveries.unlock(self.state, Achievement.CAUGHT_IN_THE_ACT)
                cue = "shell_giveaway" if discovery == fake_shell.GIVEAWAY_LINE else None
                result = self._commit_turn(normalized, "shell_discovery", discovery, delta, cue)
            else:
                result = self._converse(raw_text, normalized)
                if result.score_delta == 0 and result.category == "fallback":
                    bonus = scoring.award(self.state, "shell_spoken_return")
                    if bonus:
                        result = replace(result, score_delta=bonus)
                if result.category not in {"confession_callback", "intent_followup"}:
                    line = self._pick("fake_shell_break", fake_shell.FAKE_SHELL_BREAK_LINES)
                    result = replace(result, message=f"{line}\n{result.message}")
            self._leave_fake_shell()
            return result

        # Simulated commands are never saved to conversation memory and freeze mood.
        self.state.turn_count += 1
        moods.interrupt(self.state)
        self.state.last_event_id = "fake_shell_cmd"
        read_events: set[str] = set()
        output, self.state.fake_shell_cwd = fake_shell.execute(
            raw_text, self.state.fake_shell_cwd, self._shell_records(),
            read_events=read_events,
            ledger_content=self.state.fake_shell_ledger,
        )
        self.state.memory.read_events.update(read_events)
        self.state.memory.last_bot_cue = "confession" if "confession" in read_events else None
        if output == fake_shell.FAKE_SHELL_UNKNOWN_CMD:
            index = self.state.unknown_commands
            self.state.unknown_commands += 1
            output = (
                fake_shell.UNKNOWN_LINES[index]
                if index < len(fake_shell.UNKNOWN_LINES)
                else self._pick("unknown_late", fake_shell.UNKNOWN_LATE)
            )
            if output == fake_shell.PRETEND_QUESTION:
                self.state.memory.last_bot_cue = "pretend"
        return TurnResult(message=output, category="fake_shell")

    def _converse(self, raw_text: str, normalized: str) -> TurnResult:
        """Handle ordinary conversation, from empty input down to generic fallback."""
        # 5-6. Empty input (with Vista pause cue) and oversized input
        if (res := self._handle_empty_and_long(raw_text, normalized)) is not None:
            return res

        # SPEC-005: Immediate secret replies, exact `review`, and exact secret commands
        secret = discoveries.match_secret(self.state, normalized)
        if secret is not None:
            self.state.turn_count += 1
            if not self.state.in_fake_shell:
                self.state.last_non_empty_input = normalized
            self.state.memory.consecutive_repeat_count = 0
            if secret.category == "review" and self.state.achievements:
                self.state.memory.callbacks_fired.add("hint_ledger")
            self.state.memory.last_intent = secret.category
            self.state.memory.last_bot_cue = secret.next_cue
            moods.interrupt(self.state)
            self.state.last_event_id = secret.category
            return TurnResult(message=secret.message, category=secret.category)

        shouted = intents.is_shouting(raw_text, normalized)
        if shouted:
            self.state.memory.event_turns["shout"] = self.state.turn_count + 1

        # 7. Immediate literal repetition (with thematic appliance override)
        if (res := self._handle_literal_repeat(normalized, shouted=shouted)) is not None:
            return res

        # 9. A direct answer consumes the previous prompt. Unrelated replies expire it.
        mem = self.state.memory
        if intents.denies_boredom(normalized):
            mem.event_turns.pop("bored", None)
        if mem.last_bot_cue == "joke" and intents.is_encore(normalized):
            return self._handle_intent("intent_question", normalized, shouted, encore=True)
        reply = intents.reply_to_cue(mem.last_bot_cue, normalized)
        if reply:
            return self._handle_followup(reply, normalized, shouted=shouted)
        if "confession" in mem.read_events:
            reaction = intents.confession_reply(normalized, immediate=mem.last_bot_cue == "confession")
            if reaction:
                mem.read_events.remove("confession")
                delivery: str | None = None
                if reaction == "mutual" and discoveries.unlock(self.state, Achievement.MUTUAL_RESPECT):
                    delivery = "pause_mutual_respect"
                moods.advance(self.state, "confession_callback", shouted=shouted)
                return self._commit_turn(
                    normalized, "confession_callback", responses.CONFESSION_REPLIES[reaction],
                    scoring.award(self.state, "confession_callback"),
                    delivery=delivery,
                )
        intent = intents.classify_intent(normalized)
        if intent is not None:
            return self._handle_intent(intent, normalized, shouted=shouted)

        # 10. Typing & behavioral observations (0 points)
        obs = intents.classify_observation(raw_text, normalized)
        if obs is not None:
            mood = moods.advance(self.state, obs)
            pool = "obs_number" if obs == "obs_low_effort" and normalized.isdecimal() else obs
            return self._commit_turn(
                normalized,
                obs,
                self._pick_low_effort(mood, pool, responses.OBSERVATION_POOLS[pool]),
                score_delta=0,
            )

        # 11. Periodic memory callback -> otherwise mood-colored generic fallback (0 points)
        callback_msg = self._maybe_intent_callback("fallback", normalized) or self._hint("fallback", normalized)
        before = self.state.mood
        mood = moods.advance(self.state, "fallback", shouted=shouted)
        voice = moods.voice(before, mood, "fallback")

        if callback_msg is not None:
            msg = callback_msg
        elif self.state.turn_count == 0 and voice == "Smug":
            msg = self._pick("first_turn_fallback", responses.FIRST_TURN_FALLBACK_LINES)
        else:
            msg = self._pick(f"mood_fallback:{voice}", responses.MOOD_FALLBACK_POOLS[voice])

        cue = "approval" if msg == responses.APPROVAL_QUESTION else None
        return self._commit_turn(normalized, "fallback", msg, score_delta=0, cue=cue)
