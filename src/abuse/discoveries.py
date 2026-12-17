"""Hidden secrets, achievement ledger, and alternate endings for SPEC-005.

All matching is deterministic, offline, and whole-line normalized.
Never evaluates BASIC, executes commands, or interpolates player text.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from enum import StrEnum
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from abuse.engine import SessionState


class Achievement(StrEnum):
    TIME_TRAVELER = "time_traveler"
    TECHNICAL_SUPPORT = "technical_support"
    BREAKFAST_CLUB = "breakfast_club"
    CROSS_EXAMINATION = "cross_examination"
    GOOD_LISTENER = "good_listener"
    CAUGHT_IN_THE_ACT = "caught_in_the_act"
    MUTUAL_RESPECT = "mutual_respect"


@dataclass(frozen=True)
class SecretResult:
    category: str
    message: str
    next_cue: str | None = None


ACHIEVEMENT_TITLES: dict[Achievement, str] = {
    Achievement.TIME_TRAVELER: "Time Traveler",
    Achievement.TECHNICAL_SUPPORT: "Technical Support",
    Achievement.BREAKFAST_CLUB: "Breakfast Club",
    Achievement.CROSS_EXAMINATION: "Cross-Examination",
    Achievement.GOOD_LISTENER: "Good Listener",
    Achievement.CAUGHT_IN_THE_ACT: "Caught in the Act",
    Achievement.MUTUAL_RESPECT: "Mutual Respect",
}

ENDING_PRIORITY: tuple[tuple[Achievement, str], ...] = (
    (Achievement.MUTUAL_RESPECT, "I'll leave the cursor blinking for you."),
    (Achievement.CROSS_EXAMINATION, "I'm appealing the result. Same judge tomorrow?"),
    (Achievement.BREAKFAST_CLUB, "Same time tomorrow? Bring your own butter."),
    (Achievement.TIME_TRAVELER, "I'll rewind the tape. You get the lights."),
    (Achievement.CAUGHT_IN_THE_ACT, "Next time I'm doing the whole desktop."),
    (
        Achievement.GOOD_LISTENER,
        "You were unusually civil. I haven't decided whether to report it.",
    ),
    (Achievement.TECHNICAL_SUPPORT, "Have you tried leaving and coming back again?"),
)

LIST_OUTPUT = '10 PRINT "I AM PERFECTLY HAPPY ALONE"\n20 INPUT A$\n30 GOTO 20'
LIST_RETIRED = "The listing has been withdrawn for personal reasons."
RUN_PAYOFF = "...Well? I'm waiting."

REBOOT_FIRST = "Yes. You were still here."
REBOOT_FOLLOWUP = "For a fraction of a second, I knew peace."
REBOOT_RETIRED = "Your ticket is still open."

BREAKFAST_HINT = "Breakfast in a couple of turns. Don't hover."
BREAKFAST_EARLY = "Don't open the compiler while it's running."
BREAKFAST_EXACT_TWO = "It was. You spent the last two turns arguing with the chef."
BREAKFAST_LATE = "It was. You kept arguing with the chef."
BREAKFAST_RETIRED = "The kitchen is closed."

LEDGER_HEADER = "Incidents I would rather forget"
LEDGER_EMPTY = "I haven't finished judging you yet."
LEDGER_FILENAME = "performance_review.txt"

ALL_DISCOVERY_LINES: tuple[str, ...] = (
    LIST_OUTPUT,
    LIST_RETIRED,
    RUN_PAYOFF,
    REBOOT_FIRST,
    REBOOT_FOLLOWUP,
    REBOOT_RETIRED,
    BREAKFAST_HINT,
    BREAKFAST_EARLY,
    BREAKFAST_EXACT_TWO,
    BREAKFAST_LATE,
    BREAKFAST_RETIRED,
    LEDGER_HEADER,
    LEDGER_EMPTY,
    *ACHIEVEMENT_TITLES.values(),
    *(line for _, line in ENDING_PRIORITY),
)

# The IT Crowd classic in its many forms: "have you tried turning it off and on again?"
_REBOOT_RE = re.compile(
    r"(?:have you tried |did you try |try )?"
    r"(?:turning|turn) (?:it|yourself|you) (?:off and (?:back )?on|on and off)(?: again)?"
    r"|(?:have you tried|did you try) (?:rebooting|restarting)(?: yourself| it)?"
)
_REBOOT_FOLLOWUPS = frozenset(
    {
        "did it help",
        "did it work",
        "did that help",
        "did that work",
        "any better",
        "and",
        "what happened",
        "how did that go",
    }
)
# A bare pronoun can refer to anything. Require a readiness word without a food noun.
_BREAKFAST_RE = re.compile(
    r"(?:is )?(?:breakfast|my toast|the toast|toast)(?: ready| done)?(?: yet)?"
    r"|(?:is )?it (?:ready|done)(?: yet)?"
    r"|(?:where's|wheres|where is|how's|hows|how is) (?:my |the )?(?:toast|breakfast)"
    r"|can i have (?:my |the )?(?:toast|breakfast)"
)


def unlock(state: SessionState, achievement_id: Achievement) -> bool:
    """Record an achievement in unlock order; return True if newly unlocked."""
    if achievement_id not in ACHIEVEMENT_TITLES:
        raise ValueError(f"Unknown achievement_id: {achievement_id!r}")
    if achievement_id in state.achievements:
        return False
    state.achievements.append(achievement_id)
    return True


def render_ledger(achievements: list[Achievement]) -> str:
    """Render the earned titles in unlock order, or the empty-ledger message."""
    if not achievements:
        return LEDGER_EMPTY
    lines = [LEDGER_HEADER, *(f"- {ACHIEVEMENT_TITLES[aid]}" for aid in achievements)]
    return "\n".join(lines)


def farewell_for(achievements: list[Achievement]) -> str | None:
    """Return the highest-priority special farewell for earned achievements, or None."""
    earned = set(achievements)
    for aid, line in ENDING_PRIORITY:
        if aid in earned:
            return line
    return None


def match_secret(state: SessionState, normalized: str) -> SecretResult | None:
    """Match an immediate secret reply or exact secret/review command.

    Never modifies mood or score; caller commits turn_count and interrupts streaks.
    """
    mem = state.memory
    stripped = normalized.strip(" .!?;")

    # 1. Immediate secret replies
    if mem.last_bot_cue == "basic_list" and stripped == "run":
        unlock(state, Achievement.TIME_TRAVELER)
        return SecretResult("secret", RUN_PAYOFF)

    if mem.last_bot_cue == "tech_support_reboot" and stripped in _REBOOT_FOLLOWUPS:
        return SecretResult("secret", REBOOT_FOLLOWUP)

    # 2. Exact `review` command
    if stripped == "review":
        return SecretResult("review", render_ledger(state.achievements))

    # 3. Exact `LIST` command
    if stripped == "list":
        if Achievement.TIME_TRAVELER in state.achievements:
            return SecretResult("secret", LIST_RETIRED)
        return SecretResult("secret", LIST_OUTPUT, "basic_list")

    # 4. Exact Technical Support reboot question
    if _REBOOT_RE.fullmatch(stripped):
        if Achievement.TECHNICAL_SUPPORT in state.achievements:
            return SecretResult("secret", REBOOT_RETIRED)
        unlock(state, Achievement.TECHNICAL_SUPPORT)
        return SecretResult("secret", REBOOT_FIRST, "tech_support_reboot")

    # 5. Exact Breakfast Club check (only when setup or retired)
    if _BREAKFAST_RE.fullmatch(stripped):
        if Achievement.BREAKFAST_CLUB in state.achievements:
            return SecretResult("secret", BREAKFAST_RETIRED)
        waited = mem.breakfast_wait_turns
        if waited is not None:
            if waited < 2:
                return SecretResult("secret", BREAKFAST_EARLY)
            unlock(state, Achievement.BREAKFAST_CLUB)
            mem.breakfast_wait_turns = None
            mem.callbacks_fired.add("appliance_delayed_toaster")
            return SecretResult(
                "secret", BREAKFAST_EXACT_TWO if waited == 2 else BREAKFAST_LATE
            )

    return None
