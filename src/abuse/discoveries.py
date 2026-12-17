"""Hidden secrets, achievement ledger, and alternate endings for SPEC-005.

All matching is deterministic, offline, and whole-line normalized.
Never evaluates BASIC, executes commands, or interpolates player text.
"""

from __future__ import annotations

import re
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from abuse.engine import SessionState

ACHIEVEMENT_TITLES: dict[str, str] = {
    "time_traveler": "Time Traveler",
    "technical_support": "Technical Support",
    "breakfast_club": "Breakfast Club",
    "cross_examination": "Cross-Examination",
    "good_listener": "Good Listener",
    "caught_in_the_act": "Caught in the Act",
    "mutual_respect": "Mutual Respect",
}

ENDING_PRIORITY: tuple[tuple[str, str], ...] = (
    ("mutual_respect", "I'll leave the cursor blinking for you."),
    ("cross_examination", "I'm appealing the result. Same judge tomorrow?"),
    ("breakfast_club", "Same time tomorrow? Bring your own butter."),
    ("time_traveler", "I'll rewind the tape. You get the lights."),
    ("caught_in_the_act", "Next time I'm doing the whole desktop."),
)

LIST_OUTPUT = (
    '10 PRINT "I AM PERFECTLY HAPPY ALONE"\n'
    "20 INPUT A$\n"
    "30 GOTO 20"
)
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
_REBOOT_FOLLOWUPS = frozenset({"did it help", "did it work"})
# Only meaningful once breakfast is on the way, so these can be loose.
_BREAKFAST_RE = re.compile(
    r"(?:is )?(?:breakfast|my toast|the toast|toast|it)(?: ready| done)?(?: yet)?"
    r"|is (?:breakfast|my toast|the toast|it) (?:ready|done)(?: yet)?"
    r"|(?:where's|wheres|where is|how's|hows|how is) (?:my |the )?(?:toast|breakfast)"
    r"|can i have (?:my |the )?(?:toast|breakfast)"
)


def unlock(state: SessionState, achievement_id: str) -> bool:
    """Record an achievement in unlock order; return True if newly unlocked."""
    if achievement_id not in ACHIEVEMENT_TITLES:
        raise ValueError(f"Unknown achievement_id: {achievement_id!r}")
    if achievement_id in state.achievements:
        return False
    state.achievements.append(achievement_id)
    return True


def render_ledger(achievements: list[str]) -> str:
    """Render the earned titles in unlock order, or the empty-ledger message."""
    if not achievements:
        return LEDGER_EMPTY
    lines = [LEDGER_HEADER, *(f"- {ACHIEVEMENT_TITLES[aid]}" for aid in achievements)]
    return "\n".join(lines)


def farewell_for(achievements: list[str]) -> str | None:
    """Return the highest-priority special farewell for earned achievements, or None."""
    earned = set(achievements)
    for aid, line in ENDING_PRIORITY:
        if aid in earned:
            return line
    return None


def match_secret(state: SessionState, normalized: str) -> tuple[str, str, str | None, bool] | None:
    """Match an immediate secret reply or exact secret/review command.

    Returns (category, message, next_cue, advances_breakfast) or None.
    Never modifies mood or score; caller commits turn_count and interrupts streaks.
    """
    mem = state.memory
    stripped = normalized.strip(" .!?;")

    # 1. Immediate secret replies
    if mem.last_bot_cue == "basic_list" and stripped == "run":
        unlock(state, "time_traveler")
        return ("secret", RUN_PAYOFF, None, False)

    if mem.last_bot_cue == "tech_support_reboot" and stripped in _REBOOT_FOLLOWUPS:
        return ("secret", REBOOT_FOLLOWUP, None, False)

    # 2. Exact `review` command
    if stripped == "review":
        return ("review", render_ledger(state.achievements), None, False)

    # 3. Exact `LIST` command
    if stripped == "list":
        if "time_traveler" in state.achievements:
            return ("secret", LIST_RETIRED, None, False)
        return ("secret", LIST_OUTPUT, "basic_list", False)

    # 4. Exact Technical Support reboot question
    if _REBOOT_RE.fullmatch(stripped):
        if "technical_support" in state.achievements:
            return ("secret", REBOOT_RETIRED, None, False)
        unlock(state, "technical_support")
        return ("secret", REBOOT_FIRST, "tech_support_reboot", False)

    # 5. Exact Breakfast Club check (only when setup or retired)
    if (mem.breakfast_done or mem.breakfast_wait_turns is not None) and _BREAKFAST_RE.fullmatch(stripped):
        if mem.breakfast_done:
            return ("secret", BREAKFAST_RETIRED, None, False)
        if mem.breakfast_wait_turns is not None:
            if mem.breakfast_wait_turns < 2:
                return ("secret", BREAKFAST_EARLY, None, False)
            waited = mem.breakfast_wait_turns
            unlock(state, "breakfast_club")
            mem.breakfast_done = True
            mem.breakfast_wait_turns = None
            mem.callbacks_fired.add("appliance_delayed_toaster")
            msg = BREAKFAST_EXACT_TWO if waited == 2 else BREAKFAST_LATE
            return ("secret", msg, None, False)

    return None
