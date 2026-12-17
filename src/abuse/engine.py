"""Pure conversational state machine for SPEC-001 & SPEC-002 (v0.2.0)."""

from __future__ import annotations

import random
from dataclasses import dataclass, field

from abuse import intents, responses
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
    last_response_indices: dict[str, int] = field(default_factory=dict)
    shuffle_bags: dict[str, list[int]] = field(default_factory=dict)
    memory: SessionMemory = field(default_factory=SessionMemory)


class Engine:
    """Deterministic conversational engine for SPEC-001 & SPEC-002."""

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

    def _enter_support_mode(self) -> None:
        """Enter support mode and drop pending joke setups so none fire after `resume`."""
        self.state.in_support_mode = True
        self.state.memory.last_intent = None
        self.state.memory.last_bot_cue = None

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

        if normalized == "really exit":
            return TurnResult(
                message=responses.SUPPORT_EXIT_MESSAGE,
                category="real_exit",
                should_exit=True,
            )
        if normalized == "resume":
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

        if normalized == "really exit":
            parting = self._pick("real_exit", responses.REAL_EXIT_LINES)
            return TurnResult(
                message=f"{parting}\n{self.format_summary()}",
                category="real_exit",
                should_exit=True,
            )

        if is_exit_help_request(normalized):
            self.state.turn_count += 1
            self.state.last_non_empty_input = normalized
            mem.consecutive_repeat_count = 0
            mem.last_bot_cue = None
            return TurnResult(
                message=self._pick("exit_help", responses.EXIT_HELP_LINES),
                category="exit_help",
            )

        if normalized in {"exit", "quit"}:
            self.state.turn_count += 1
            self.state.exit_attempts += 1
            self.state.last_non_empty_input = normalized
            mem.consecutive_repeat_count = 0
            mem.last_bot_cue = None
            mem.event_turns["exit_attempt"] = self.state.turn_count

            # 3rd+ exit attempt ALWAYS reveals mandatory exit instructions.
            if self.state.exit_attempts >= 3:
                msg = self._pick("exit_discovery", responses.EXIT_DISCOVERY_LINES)
            else:
                bored_turn = mem.event_turns.get("bored")
                if (
                    bored_turn is not None
                    and (self.state.turn_count - bored_turn) <= 2
                    and "bored_exit" not in mem.callbacks_fired
                ):
                    mem.callbacks_fired.add("bored_exit")
                    mem.last_callback_turn = self.state.turn_count
                    msg = responses.EXIT_BORED_CALLBACK_LINE
                else:
                    msg = self._pick("exit_attempt", responses.EXIT_ATTEMPT_LINES)
            return TurnResult(message=msg, category="exit_attempt")

        return None

    def _handle_empty_and_long(self, raw_text: str, normalized: str) -> TurnResult | None:
        """Handle empty input (with Vista pause cue) and oversized input (> 500 chars)."""
        mem = self.state.memory

        if normalized == "":
            self.state.turn_count += 1
            if mem.last_bot_cue == "need_a_second":
                mem.last_bot_cue = None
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
            mem.last_bot_cue = None
            return TurnResult(
                message=self._pick("long_input", responses.LONG_INPUT_LINES),
                category="long_input",
            )

        return None

    def _handle_appliance(self, appliance: str, shouted: bool) -> TurnResult:
        """Handle thematic appliance mentions with escalating payoff and retirement."""
        mem = self.state.memory
        self.state.turn_count += 1
        self.state.score += 1

        if mem.appliance_type == appliance:
            mem.appliance_mentions += 1
        else:
            mem.appliance_type = appliance
            mem.appliance_mentions = 1
            mem.appliance_first_turn = self.state.turn_count
            mem.appliance_climax_reached = False
        mem.appliance_last_turn = self.state.turn_count

        seq = responses.APPLIANCE_SEQUENCES[appliance]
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

        if shouted and not mem.appliance_climax_reached:
            msg = f"{responses.SHOUT_PREFIX}{msg}"

        mem.last_intent = "intent_appliance"
        mem.last_bot_cue = None
        return TurnResult(message=msg, category="intent_appliance", score_delta=1)

    def _handle_literal_repeat(self, normalized: str, shouted: bool) -> TurnResult | None:
        """Handle literal repetition (unless thematic appliance escalation is still active)."""
        # A repeated self-insult must not get "Yes. We've established that."
        if normalized != self.state.last_non_empty_input or intents.is_self_deprecation(normalized):
            self.state.memory.consecutive_repeat_count = 0
            return None

        # Let active thematic appliance gag escalate to climax even on literal repeats.
        appliance = intents.detect_appliance(normalized)
        if appliance is not None and not self.state.memory.appliance_climax_reached:
            return self._handle_appliance(appliance, shouted=shouted)

        mem = self.state.memory
        self.state.turn_count += 1
        mem.consecutive_repeat_count += 1
        mem.last_bot_cue = None
        idx = min(mem.consecutive_repeat_count - 1, len(responses.REPEAT_ESCALATION_LINES) - 1)
        return TurnResult(
            message=responses.REPEAT_ESCALATION_LINES[idx],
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
        if mem.last_callback_turn is not None and (next_turn - mem.last_callback_turn) < CALLBACK_COOLDOWN:
            return False
        return True

    def _maybe_intent_callback(self, intent: str) -> str | None:
        """Return an in-intent memory callback if eligible for this intent."""
        mem = self.state.memory
        eligible_intents = {"intent_purpose", "intent_question", "intent_nostalgia", "intent_compliment", "fallback"}
        if intent not in eligible_intents:
            return None

        # 1. Delayed post-climax appliance callback
        if (
            mem.appliance_type is not None
            and mem.appliance_climax_reached
            and self._callback_allowed(f"appliance_delayed_{mem.appliance_type}", mem.appliance_last_turn)
        ):
            key = f"appliance_delayed_{mem.appliance_type}"
            mem.callbacks_fired.add(key)
            mem.last_callback_turn = self.state.turn_count + 1
            return responses.APPLIANCE_CLIMAX_DELAYED_CALLBACKS[mem.appliance_type]

        # 2. Active appliance grudge callback (strictly matching recorded appliance_type)
        if (
            mem.appliance_type is not None
            and not mem.appliance_climax_reached
            and intent in {"intent_purpose", "intent_question", "fallback"}
            and self._callback_allowed(f"appliance_{mem.appliance_type}", mem.appliance_first_turn)
        ):
            key = f"appliance_{mem.appliance_type}"
            mem.callbacks_fired.add(key)
            mem.last_callback_turn = self.state.turn_count + 1
            return responses.APPLIANCE_CALLBACKS[mem.appliance_type]

        # 3. General event callbacks (shout, exit_attempt, compliment)
        for event_key in ("exit_attempt", "shout", "compliment"):
            if intent == "intent_compliment" and event_key == "compliment":
                continue
            if self._callback_allowed(event_key, mem.event_turns.get(event_key)):
                mem.callbacks_fired.add(event_key)
                mem.last_callback_turn = self.state.turn_count + 1
                return responses.MEMORY_CALLBACKS[event_key]

        return None

    def _handle_intent(self, intent: str, normalized: str, shouted: bool) -> TurnResult:
        """Handle recognized conversational intents, multi-turn combos, and in-intent callbacks."""
        mem = self.state.memory

        if intent == "intent_appliance":
            appliance = intents.detect_appliance(normalized)
            assert appliance is not None
            self.state.last_non_empty_input = normalized
            return self._handle_appliance(appliance, shouted=shouted)

        # Multi-turn combo: Insult -> Apology -> Backpedal
        if intent == "intent_apology":
            if mem.last_bot_cue == "insult_apology_1":
                self.state.turn_count += 1
                self.state.score += 1
                self.state.last_non_empty_input = normalized
                mem.last_intent = intent
                mem.last_bot_cue = None
                mem.event_turns["apology"] = self.state.turn_count
                return TurnResult(
                    message=responses.INSULT_APOLOGY_STEP_2,
                    category="intent_apology",
                    score_delta=1,
                )
            if mem.last_intent == "intent_insult":
                self.state.turn_count += 1
                self.state.score += 1
                self.state.last_non_empty_input = normalized
                mem.last_intent = intent
                mem.last_bot_cue = "insult_apology_1"
                mem.event_turns["apology"] = self.state.turn_count
                return TurnResult(
                    message=responses.INSULT_APOLOGY_STEP_1,
                    category="intent_apology",
                    score_delta=1,
                )

        # Multi-turn setup: Vista jab sets "need_a_second" cue
        if intent == "intent_nostalgia" and intents.mentions_vista(normalized):
            self.state.turn_count += 1
            self.state.score += 1
            self.state.last_non_empty_input = normalized
            mem.last_intent = intent
            mem.last_bot_cue = "need_a_second"
            mem.event_turns["vista"] = self.state.turn_count
            msg = f"{responses.SHOUT_PREFIX}{responses.VISTA_RESPONSE}" if shouted else responses.VISTA_RESPONSE
            return TurnResult(message=msg, category="intent_nostalgia", score_delta=1)

        # Check for eligible in-intent memory callback before generic pool pick
        callback_msg = self._maybe_intent_callback(intent)

        self.state.turn_count += 1
        self.state.score += 1
        self.state.last_non_empty_input = normalized
        mem.last_intent = intent
        mem.last_bot_cue = None

        # Record notable events in structured memory
        if intent == "intent_insult":
            mem.event_turns["insult"] = self.state.turn_count
        elif intent == "intent_compliment":
            mem.event_turns["compliment"] = self.state.turn_count
        elif intent == "intent_apology":
            mem.event_turns["apology"] = self.state.turn_count
        elif intent == "intent_dismissal" and intents.mentions_boredom(normalized):
            mem.event_turns["bored"] = self.state.turn_count

        if callback_msg is not None:
            msg = f"{responses.SHOUT_PREFIX}{callback_msg}" if shouted else callback_msg
            return TurnResult(message=msg, category=intent, score_delta=1)

        if intent == "intent_dismissal" and intents.is_bye_dismissal(normalized):
            msg = self._pick("intent_dismissal_bye", responses.INTENT_POOLS["intent_dismissal_bye"])
        elif intent == "intent_question" and intents.is_math_question(normalized):
            msg = self._pick("intent_question_math", responses.INTENT_POOLS["intent_question_math"])
        elif intent == "intent_question" and intents.is_joke_request(normalized):
            msg = self._pick("intent_question_joke", responses.INTENT_POOLS["intent_question_joke"])
        elif intent == "intent_question" and intents.is_yes_no_question(normalized):
            msg = self._pick("intent_question_yes_no", responses.INTENT_POOLS["intent_question_yes_no"])
        else:
            msg = self._pick(intent, responses.INTENT_POOLS[intent])

        if shouted:
            msg = f"{responses.SHOUT_PREFIX}{msg}"

        return TurnResult(message=msg, category=intent, score_delta=1)

    def respond(self, raw_text: str) -> TurnResult:
        """Evaluate raw_text strictly according to SPEC-001 & SPEC-002 precedence."""
        normalized = normalize_input(raw_text)

        # 1. Safety & sticky support mode
        if (res := self._handle_safety_or_support(normalized)) is not None:
            return res

        # 2-4. Real exit, explicit exit help, standard exit attempts
        if (res := self._handle_exit_controls(normalized)) is not None:
            return res

        # 5-6. Empty input (with Vista pause cue) and oversized input
        if (res := self._handle_empty_and_long(raw_text, normalized)) is not None:
            return res

        shouted = intents.is_shouting(raw_text, normalized)
        if shouted:
            self.state.memory.event_turns["shout"] = self.state.turn_count + 1

        # 7. Immediate literal repetition (with thematic appliance override)
        if (res := self._handle_literal_repeat(normalized, shouted=shouted)) is not None:
            return res

        # 9. Multi-turn combos & recognized conversational intent
        intent = intents.classify_intent(normalized)
        if intent is not None:
            return self._handle_intent(intent, normalized, shouted=shouted)

        # 10. Typing & behavioral observations
        obs = intents.classify_observation(raw_text, normalized)
        if obs is not None:
            self.state.turn_count += 1
            self.state.score += 1
            self.state.last_non_empty_input = normalized
            self.state.memory.last_intent = obs
            self.state.memory.last_bot_cue = None
            return TurnResult(
                message=self._pick(obs, responses.OBSERVATION_POOLS[obs]),
                category=obs,
                score_delta=1,
            )

        # 11. Periodic memory callback -> otherwise generic fallback
        callback_msg = self._maybe_intent_callback("fallback")
        is_first_turn = self.state.turn_count == 0
        self.state.turn_count += 1
        self.state.score += 1
        self.state.last_non_empty_input = normalized
        self.state.memory.last_intent = "fallback"
        self.state.memory.last_bot_cue = None

        if callback_msg is not None:
            msg = callback_msg
        elif is_first_turn:
            msg = self._pick("first_turn_fallback", responses.FIRST_TURN_FALLBACK_LINES)
        else:
            msg = self._pick("fallback", responses.FALLBACK_LINES)

        return TurnResult(
            message=msg,
            category="fallback",
            score_delta=1,
            should_exit=False,
        )
