"""One-time topic and bonus credit. No dialogue or input parsing here."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from abuse.engine import SessionState

# Event -> (credit key, value, ordinary topic consumed by the bonus).
_BONUSES = {
    "branch_contradiction": ("branch_contradiction", 5, "intent_ai_tech"),
    "branch_rebuttal": ("branch_rebuttal", 3, "intent_ai_tech"),
    "math_right": ("calc_answer", 3, "appliance:calculator"),
    "toast_order": ("toast_order", 3, "appliance:toaster"),
    "sincere": ("sincere_compliment", 3, "intent_compliment"),
    "vista_pause": ("vista_pause", 3, "vista_pause"),
    "shell_discovery": ("shell_discovery", 5, "shell_discovery"),
}


def award(state: SessionState, event: str | None) -> int:
    """Apply a single award and return its delta. Spent bonuses never fall through."""
    if event is None or event == "intent_self_deprecation":
        return 0
    if event in _BONUSES:
        key, points, topic = _BONUSES[event]
        if key in state.credited_bonuses:
            return 0
        state.credited_bonuses.add(key)
    else:
        topic, points = event, 1
        if topic in state.credited_topics:
            return 0
    state.credited_topics.add(topic)
    state.score += points
    return points


def followup(state: SessionState, reply: str) -> int:
    return award(state, reply if reply in _BONUSES else f"followup:{reply}")


def summary(state: SessionState) -> str:
    turns = "turn" if state.turn_count == 1 else "turns"
    return (
        f"Session summary: {state.turn_count} {turns} | Buttons pushed: {state.score}\n"
        f"Bonuses earned: {len(state.credited_bonuses)} | Times I lost my composure: {state.flustered_count}"
    )
