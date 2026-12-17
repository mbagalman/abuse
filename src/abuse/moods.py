"""Session-local temperament and choice of voice for a resolved turn."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from abuse.engine import SessionState

_BRIEF = {"Bored", "Reluctantly impressed"}
_LOW_EFFORT = {"empty", "repeat", "obs_gibberish", "obs_low_effort"}


def interrupt(state: SessionState) -> None:
    state.low_effort_streak = 0
    state.last_turn_provocation = False
    state.neutral_turn_streak = 0


def advance(
    state: SessionState,
    event: str,
    *,
    shouted: bool = False,
    delta: int = 0,
    ai_jab: bool = False,
    retired: bool = False,
) -> str:
    """Resolve the first matching transition, counting entries rather than turns."""
    previous = state.mood
    appliance = event.startswith("appliance:")
    challenge = ai_jab or event == "intent_insult"
    rebuttal = event == "followup:branch_rebuttal"
    provoked = (
        challenge
        or (appliance and not retired)
        or rebuttal
        or event == "followup:branch_contradiction"
    )
    state.low_effort_streak = state.low_effort_streak + 1 if event in _LOW_EFFORT else 0
    neutral = 0

    if delta == 5 or (event == "followup:sincere" and delta == 3):
        mood = "Reluctantly impressed"
    elif rebuttal or (
        previous in {"Defensive", "Flustered"}
        and state.last_turn_provocation
        and provoked
    ):
        mood = "Flustered"
    elif state.low_effort_streak >= 3:
        mood = "Bored"
    elif shouted or event in {"repeat", "obs_shouting"}:
        mood = "Annoyed"
    elif event == "intent_compliment":
        mood = "Suspicious"
    elif challenge or appliance:
        mood = "Defensive"
    elif previous in _BRIEF or state.neutral_turn_streak >= 1:
        mood = "Smug"
    else:
        mood = previous
        neutral = 1

    if mood == "Flustered" and previous != mood:
        state.flustered_count += 1
    state.neutral_turn_streak = neutral
    state.mood = mood
    state.last_turn_provocation = provoked
    state.last_event_id = event
    return mood


def voice(before: str, after: str, intent: str) -> str:
    """Let a short-lived mood color the response that interrupts it."""
    if before in _BRIEF or (
        intent == "intent_insult" and before in {"Smug", "Suspicious"}
    ):
        return before
    return after
