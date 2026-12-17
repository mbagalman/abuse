"""Pure conversational state machine for SPEC-001 through SPEC-003."""

from __future__ import annotations

import random
from dataclasses import dataclass, field, replace

from abuse import fake_shell, intents, responses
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
    silent_turns: int = 0
    event_turns: dict[str, int] = field(default_factory=dict)
    last_intent: str | None = None
    last_bot_cue: str | None = None
    consecutive_repeat_count: int = 0
    callbacks_fired: set[str] = field(default_factory=set)
    last_callback_turn: int | None = None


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
    unknown_commands: int = 0
    last_response_indices: dict[str, int] = field(default_factory=dict)
    shuffle_bags: dict[str, list[int]] = field(default_factory=dict)
    memory: SessionMemory = field(default_factory=SessionMemory)


class Engine:
    """Deterministic conversational engine for SPEC-001 through SPEC-003."""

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
        turn_label = "turn" if self.state.turn_count == 1 else "turns"
        return f"Session summary: {self.state.turn_count} {turn_label} | Score: {self.state.score}"

    @property
    def prompt(self) -> str:
        """Return the active CLI prompt (normal `> ` or simulated PowerShell)."""
        if self.state.in_fake_shell:
            return fake_shell.format_prompt(self.state.fake_shell_cwd)
        return "> "

    def _shell_records(self) -> set[str]:
        """Expose only authored event keys to the simulation."""
        mem = self.state.memory
        records = mem.appliance_grudges | mem.event_turns.keys()
        if mem.silent_turns >= 2:
            records.add("silence")
        if self.state.exit_attempts >= 2:
            records.add("escape")
        return records

    def _leave_fake_shell(self) -> None:
        self.state.in_fake_shell = False
        self.state.fake_shell_cwd = ()

    def _enter_support_mode(self) -> None:
        """Enter support mode and drop pending joke setups and any fake shell prank."""
        self.state.in_support_mode = True
        self._leave_fake_shell()
        self.state.last_non_empty_input = None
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
            message = (
                responses.SUPPORT_INITIAL_MESSAGE
                if first_trigger
                else responses.SUPPORT_FOLLOWUP_MESSAGE
            )
            return TurnResult(message=message, category="safety_support")

        if is_grief_input(normalized):
            self._enter_support_mode()
            return TurnResult(message=responses.SUPPORT_GRIEF_MESSAGE, category="safety_grief")

        if not self.state.in_support_mode:
            return None

        if intents.is_command(normalized, "really exit"):
            return TurnResult(
                message=responses.SUPPORT_EXIT_MESSAGE,
                category="real_exit",
                should_exit=True,
            )
        if intents.is_command(normalized, "resume"):
            self.state.in_support_mode = False
            return TurnResult(
                message=responses.SUPPORT_RESUME_MESSAGE,
                category="support_resume",
            )
        return TurnResult(
            message=responses.SUPPORT_FOLLOWUP_MESSAGE,
            category="safety_support",
        )

    def _handle_exit_controls(self, normalized: str) -> TurnResult | None:
        """Handle real exit, explicit exit help, and standard exit/quit attempts."""
        mem = self.state.memory

        if intents.is_command(normalized, "really exit"):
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

            was_in_shell = self.state.in_fake_shell
            self._leave_fake_shell()
            bored_turn = mem.event_turns.get("bored")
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
                return TurnResult(
                    message=responses.VISTA_EMPTY_FOLLOWUP,
                    category="empty",
                    score_delta=0,
                )
            return TurnResult(
                message=self._pick("empty", responses.EMPTY_LINES),
                category="empty",
            )

        if len(raw_text) > MAX_INPUT_LENGTH:
            self.state.turn_count += 1
            mem.last_intent = None
            mem.last_bot_cue = None
            return TurnResult(
                message=self._pick("long_input", responses.LONG_INPUT_LINES),
                category="long_input",
            )

        return None

    def _handle_appliance(self, appliance: str, normalized: str, shouted: bool) -> TurnResult:
        """Handle thematic appliance mentions with escalating payoff and retirement."""
        mem = self.state.memory
        turn = self.state.turn_count + 1
        mem.appliance_grudges.add(appliance)

        if mem.appliance_type == appliance:
            mem.appliance_mentions += 1
        else:
            mem.appliance_type = appliance
            mem.appliance_mentions = 1
            mem.appliance_first_turn = turn
            mem.appliance_climax_reached = appliance in mem.retired_appliances
        mem.appliance_last_turn = turn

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

        return self._scored_turn(normalized, "intent_appliance", msg, cue)

    def _handle_literal_repeat(self, normalized: str, shouted: bool) -> TurnResult | None:
        """Handle literal repetition (unless thematic appliance escalation is still active)."""
        # A repeated self-insult must not get "Yes. We've established that."
        if normalized != self.state.last_non_empty_input or intents.is_self_deprecation(normalized):
            self.state.memory.consecutive_repeat_count = 0
            return None

        # Let active thematic appliance gag escalate to climax even on literal repeats.
        appliance = intents.detect_appliance(normalized)
        if appliance is not None and not self.state.memory.appliance_climax_reached:
            return self._handle_appliance(appliance, normalized, shouted)

        mem = self.state.memory
        self.state.turn_count += 1
        mem.consecutive_repeat_count += 1
        mem.last_bot_cue = None
        mem.last_intent = None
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
            if prompt in {"are you still there", "still there", "you there"} and self._callback_allowed(
                key, mem.appliance_last_turn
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
        return None

    def _scored_turn(self, text: str, category: str, message: str, cue: str | None = None) -> TurnResult:
        """Commit one ordinary turn, expiring any unconsumed prompt."""
        self.state.turn_count += 1
        self.state.score += 1
        # Even a conversational line at a simulated prompt may contain private arguments.
        if not self.state.in_fake_shell:
            self.state.last_non_empty_input = text
        mem = self.state.memory
        mem.last_intent = category
        mem.last_bot_cue = cue
        if category in {"intent_insult", "intent_apology", "intent_compliment"}:
            mem.event_turns[category.removeprefix("intent_")] = self.state.turn_count
        elif category == "intent_dismissal" and intents.mentions_boredom(text):
            mem.event_turns["bored"] = self.state.turn_count
        elif category == "intent_ai_tech" and intents.calls_it_a_script(text):
            mem.event_turns["script"] = self.state.turn_count
        return TurnResult(message=message, category=category, score_delta=1)

    def _handle_intent(self, intent: str, normalized: str, shouted: bool) -> TurnResult:
        """Handle recognized intents, multi-turn combos and contextual callbacks."""
        mem = self.state.memory
        if intent == "intent_appliance":
            appliance = intents.detect_appliance(normalized)
            assert appliance is not None
            return self._handle_appliance(appliance, normalized, shouted)

        if intent == "intent_apology":
            if mem.last_bot_cue == "requested_apology":
                return self._scored_turn(normalized, intent, responses.CUE_LINES["apology_accepted"])
            if mem.last_bot_cue == "insult_apology_1":
                return self._scored_turn(normalized, intent, responses.INSULT_APOLOGY_STEP_2)
            if mem.last_intent == "intent_insult":
                return self._scored_turn(normalized, intent, responses.INSULT_APOLOGY_STEP_1, "insult_apology_1")

        prefix = responses.SHOUT_PREFIX if shouted else ""
        if intent == "intent_nostalgia":
            if intents.mentions_vista(normalized):
                mem.event_turns["vista"] = self.state.turn_count + 1
                return self._scored_turn(normalized, intent, prefix + responses.VISTA_RESPONSE, "need_a_second")
            if intents.owned_atari(normalized):
                return self._scored_turn(normalized, intent, responses.CUE_LINES["atari_model"], "atari_model")

        mem.last_bot_cue = None
        msg = self._maybe_intent_callback(intent, normalized)
        if msg is None:
            pool = intents.response_pool(intent, normalized, self.state.turn_count)
            msg = self._pick(pool, responses.INTENT_POOLS[pool])
            if msg == responses.SUSPICIOUS_LINE:
                mem.last_bot_cue = "suspicious"
            elif msg == responses.LEAVING_LINE:
                mem.last_bot_cue = "leaving"
        return self._scored_turn(normalized, intent, prefix + msg, mem.last_bot_cue)

    def respond(self, raw_text: str) -> TurnResult:
        """Evaluate raw_text strictly according to SPEC-001 & SPEC-002 precedence."""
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
        route = fake_shell.conversation_route(normalized) if len(raw_text) <= MAX_INPUT_LENGTH else None
        if route:
            action, discovery = route
            if action == "return":
                self.state.turn_count += 1
                msg = self._pick("fake_shell_return", fake_shell.FAKE_SHELL_RETURN_LINES)
                result = TurnResult(message=msg, category="fake_shell")
            elif discovery is not None:
                cue = "shell_giveaway" if discovery == fake_shell.GIVEAWAY_LINE else None
                result = self._scored_turn(normalized, "shell_discovery", discovery, cue)
            else:
                result = self._converse(raw_text, normalized)
                line = self._pick("fake_shell_break", fake_shell.FAKE_SHELL_BREAK_LINES)
                result = replace(result, message=f"{line}\n{result.message}")
            self._leave_fake_shell()
            return result

        # Simulated commands are never saved to conversation memory.
        self.state.turn_count += 1
        output, self.state.fake_shell_cwd = fake_shell.execute(
            raw_text, self.state.fake_shell_cwd, self._shell_records()
        )
        if output == fake_shell.FAKE_SHELL_UNKNOWN_CMD:
            index = self.state.unknown_commands
            self.state.unknown_commands += 1
            output = (
                fake_shell.UNKNOWN_LINES[index]
                if index < len(fake_shell.UNKNOWN_LINES)
                else self._pick("unknown_late", fake_shell.UNKNOWN_LATE)
            )
        return TurnResult(message=output, category="fake_shell")

    def _converse(self, raw_text: str, normalized: str) -> TurnResult:
        """Handle ordinary conversation, from empty input down to generic fallback."""
        # 5-6. Empty input (with Vista pause cue) and oversized input
        if (res := self._handle_empty_and_long(raw_text, normalized)) is not None:
            return res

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
        reply = intents.reply_to_cue(mem.last_bot_cue, normalized)
        if reply:
            cue = reply if reply in {"toast_order", "atari_friend"} else None
            return self._scored_turn(normalized, "intent_followup", responses.CUE_LINES[reply], cue)
        intent = intents.classify_intent(normalized)
        if intent is not None:
            return self._handle_intent(intent, normalized, shouted=shouted)

        # 10. Typing & behavioral observations
        obs = intents.classify_observation(raw_text, normalized)
        if obs is not None:
            pool = "obs_number" if obs == "obs_low_effort" and normalized.isdecimal() else obs
            return self._scored_turn(normalized, obs, self._pick(pool, responses.OBSERVATION_POOLS[pool]))

        # 11. Periodic memory callback -> otherwise generic fallback
        callback_msg = self._maybe_intent_callback("fallback", normalized)

        if callback_msg is not None:
            msg = callback_msg
        elif self.state.turn_count == 0:
            msg = self._pick("first_turn_fallback", responses.FIRST_TURN_FALLBACK_LINES)
        else:
            msg = self._pick("fallback", responses.FALLBACK_LINES)

        return self._scored_turn(normalized, "fallback", msg)
