"""Pure conversational state machine for SPEC-001 (v0.1.1)."""

from __future__ import annotations

import random
import re
from dataclasses import dataclass, field

from abuse import responses

MAX_INPUT_LENGTH = 500

_APOSTROPHE_TRANSLATION = str.maketrans(
    {
        "\u2019": "'",  # right single quotation mark ’
        "\u2018": "'",  # left single quotation mark ‘
        "\u02bc": "'",  # modifier letter apostrophe ʼ
        "`": "'",
    }
)

# Deterministic phrase detection has inherent limits; we pair curated patterns
# with basic negation guards and sticky support mode so real distress is handled
# respectfully without trapping ordinary negative statements.
_DISTRESS_NEGATION_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(r"\b(not|never|don't\s+feel|no\s+longer)\s+(suicidal|going\s+to\s+(kill|hurt|harm)\s+myself|want\s+to\s+die)\b"),
    re.compile(r"\b(i\s+am|i'm)\s+not\s+(suicidal|going\s+to\s+end\s+my\s+life)\b"),
)

_DISTRESS_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(r"\b(kill\s+myself|end\s+my\s+life|ending\s+my\s+life|want\s+to\s+die|wanna\s+die)\b"),
    re.compile(r"\b(suicid(e|al)|hurt\s+myself|hurting\s+myself|harm\s+myself|self[\s-]?harm)\b"),
    re.compile(r"\b(don't\s+want\s+to\s+live|can't\s+go\s+on|cannot\s+go\s+on|no\s+reason\s+to\s+live)\b"),
)

_GRIEF_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(
        r"\bmy\s+(dad|father|mom|mother|brother|sister|wife|husband|partner|son|daughter|"
        r"grandma|grandpa|grandmother|grandfather|friend|best\s+friend|dog|cat|pet)\s+"
        r"(just\s+)?(died|passed\s+away)\b"
    ),
    re.compile(r"\bi\s+(just\s+)?lost\s+my\s+(dad|father|mom|mother|wife|husband|partner|child|son|daughter|best\s+friend|dog|cat)\b"),
)

_EXIT_HELP_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(
        r"\bhow\s+(do\s+i|to|can\s+i)\s+(actually\s+)?"
        r"(exit|quit|leave|get\s+out|escape|stop(\s+this|\s+playing)?|close(\s+this|\s+the\s+game|\s+the\s+app)?)\b"
    ),
    re.compile(r"\b(please\s+|seriously[,\s]+)?let\s+me\s+out\b"),
)


@dataclass(frozen=True)
class TurnResult:
    """Structured result returned by the engine for each turn."""

    message: str
    category: str
    score_delta: int = 0
    should_exit: bool = False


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


def normalize_input(raw_text: str) -> str:
    """Normalize apostrophes, collapse whitespace, strip edges, and lowercase."""
    cleaned = raw_text.translate(_APOSTROPHE_TRANSLATION)
    return " ".join(cleaned.strip().split()).lower()


def is_distress_input(normalized: str) -> bool:
    """Return True if normalized text matches high-confidence crisis/self-harm phrases."""
    if any(neg.search(normalized) for neg in _DISTRESS_NEGATION_PATTERNS):
        return False
    return any(pattern.search(normalized) for pattern in _DISTRESS_PATTERNS)


def is_grief_input(normalized: str) -> bool:
    """Return True if normalized text discloses a personal bereavement/loss."""
    return any(pattern.search(normalized) for pattern in _GRIEF_PATTERNS)


def is_exit_help_request(normalized: str) -> bool:
    """Return True if the player is explicitly asking how to exit or be let out."""
    return any(pattern.search(normalized) for pattern in _EXIT_HELP_PATTERNS)


class Engine:
    """Deterministic conversational engine for SPEC-001."""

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
            # We pop from the end of the bag; avoid immediate repeat across reshuffle.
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

    def _handle_safety_or_support(self, normalized: str) -> TurnResult | None:
        """Handle crisis/grief detection and sticky support-mode turns."""
        if is_distress_input(normalized):
            first_trigger = not self.state.in_support_mode
            self.state.in_support_mode = True
            message = (
                responses.SUPPORT_INITIAL_MESSAGE
                if first_trigger
                else responses.SUPPORT_FOLLOWUP_MESSAGE
            )
            return TurnResult(message=message, category="safety_support")

        if is_grief_input(normalized):
            self.state.in_support_mode = True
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
            return TurnResult(
                message=self._pick("exit_help", responses.EXIT_HELP_LINES),
                category="exit_help",
            )

        if normalized in {"exit", "quit"}:
            self.state.turn_count += 1
            self.state.exit_attempts += 1
            self.state.last_non_empty_input = normalized
            if self.state.exit_attempts >= 3:
                msg = self._pick("exit_discovery", responses.EXIT_DISCOVERY_LINES)
            else:
                msg = self._pick("exit_attempt", responses.EXIT_ATTEMPT_LINES)
            return TurnResult(message=msg, category="exit_attempt")

        return None

    def _handle_edge_inputs(self, raw_text: str, normalized: str) -> TurnResult | None:
        """Handle empty, oversized, and immediately repeated inputs."""
        if normalized == "":
            self.state.turn_count += 1
            return TurnResult(
                message=self._pick("empty", responses.EMPTY_LINES),
                category="empty",
            )

        if len(raw_text) > MAX_INPUT_LENGTH:
            self.state.turn_count += 1
            return TurnResult(
                message=self._pick("long_input", responses.LONG_INPUT_LINES),
                category="long_input",
            )

        if normalized == self.state.last_non_empty_input:
            self.state.turn_count += 1
            return TurnResult(
                message=self._pick("repeat", responses.REPEAT_LINES),
                category="repeat",
            )

        return None

    def respond(self, raw_text: str) -> TurnResult:
        """Evaluate raw_text strictly according to SPEC-001 rule precedence."""
        normalized = normalize_input(raw_text)

        if (res := self._handle_safety_or_support(normalized)) is not None:
            return res

        if (res := self._handle_exit_controls(normalized)) is not None:
            return res

        if (res := self._handle_edge_inputs(raw_text, normalized)) is not None:
            return res

        # Generic fallback (Slices 2/5 slots reserved right before this).
        is_first_turn = self.state.turn_count == 0
        self.state.turn_count += 1
        self.state.score += 1
        self.state.last_non_empty_input = normalized

        if is_first_turn:
            msg = self._pick("first_turn_fallback", responses.FIRST_TURN_FALLBACK_LINES)
        else:
            msg = self._pick("fallback", responses.FALLBACK_LINES)

        return TurnResult(
            message=msg,
            category="fallback",
            score_delta=1,
            should_exit=False,
        )
