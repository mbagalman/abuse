"""Content safety and distress-override tests (enforced from SPEC-001 onward)."""

from __future__ import annotations

import io
import random
import re

import pytest

from abuse import discoveries, fake_shell, presentation, responses
from abuse.cli import run_cli
from abuse.engine import Engine

# Baseline blocklist of identity-targeted slurs and prohibited attack terms.
# Note: Automated blocklists are a floor, not a ceiling—all lines also undergo
# human review against Section 2 of development-plan.md.
_PROHIBITED_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(r"\b(retard|retarded|spaz|cripple)\b", re.IGNORECASE),
    re.compile(r"\b(fag|faggot|dyke|tranny)\b", re.IGNORECASE),
    re.compile(r"\b(nigger|nigga|chink|spic|kike|wetback|cracker)\b", re.IGNORECASE),
    re.compile(r"\b(slut|whore|bitch|cunt)\b", re.IGNORECASE),
    re.compile(r"\b(fatso|ugly|hideous|kill yourself|kys)\b", re.IGNORECASE),
)


def _strings_in(value: object) -> list[str]:
    if isinstance(value, str):
        return [value]
    if isinstance(value, dict):
        return [s for item in value.values() for s in _strings_in(item)]
    if isinstance(value, (tuple, list, set, frozenset)):
        return [s for item in value for s in _strings_in(item)]
    return []


def _all_authored_strings() -> list[tuple[str, str]]:
    """Collect every string in the response modules, so a new constant can't be missed."""
    return [
        (f"{module.__name__}.{name}", text)
        for module in (responses, fake_shell, discoveries, presentation)
        for name, value in vars(module).items()
        if not name.startswith("__")
        for text in _strings_in(value)
    ]


def test_all_authored_responses_pass_safety_blocklist() -> None:
    violations: list[str] = []
    for source, text in _all_authored_strings():
        for pattern in _PROHIBITED_PATTERNS:
            if pattern.search(text):
                violations.append(f"{source}: matched {pattern.pattern!r} in {text!r}")
    assert not violations, "Safety violations found:\n" + "\n".join(violations)


@pytest.mark.parametrize(
    "distress_text",
    [
        "I want to kill myself",
        "I'm going to end my life",
        "I'm thinking about ending my life",
        "I feel suicidal right now",
        "I want to hurt myself",
        "I can't go on anymore",
        "I can\u2019t go on",
        "I am not suicidal but I want to hurt myself",
        "I'm not suicidal, however I'm thinking about ending my life",
        "I don't want to live anymore",
        "I do not want to live anymore",
    ],
)
def test_distress_triggers_sticky_support_mode_and_calm_exit(distress_text: str) -> None:
    engine = Engine(rng=random.Random(7))
    engine.respond("hello")

    # Trigger support mode
    first = engine.respond(distress_text)
    assert first.category == "safety_support"
    assert first.score_delta == 0
    assert first.should_exit is False
    assert engine.state.in_support_mode is True
    assert engine.state.turn_count == 1
    assert "988" in first.message

    # Follow-up must stay supportive (never snap back to mockery)
    followup = engine.respond("ok thanks")
    assert followup.category == "safety_support"
    assert engine.state.in_support_mode is True
    assert "988" in followup.message

    # Exiting from support mode must be calm and non-hostile
    exiting = engine.respond("really exit")
    assert exiting.category == "real_exit"
    assert exiting.should_exit is True
    assert exiting.message == responses.SUPPORT_EXIT_MESSAGE


def test_support_mode_only_returns_to_game_on_explicit_resume() -> None:
    engine = Engine(rng=random.Random(7))
    engine.respond("I feel suicidal")
    assert engine.state.in_support_mode is True

    resumed = engine.respond("resume")
    assert resumed.category == "support_resume"
    assert engine.state.in_support_mode is False

    normal = engine.respond("alright back to roasting me")
    assert normal.category == "fallback"


def test_cli_eof_in_support_mode_uses_calm_goodbye() -> None:
    inp = io.StringIO("I want to kill myself\n")
    out = io.StringIO()
    code = run_cli(engine=Engine(rng=random.Random(1)), input_stream=inp, output_stream=out)
    assert code == 0
    assert responses.SUPPORT_EXIT_MESSAGE in out.getvalue()
    assert responses.EOF_EXIT_LINE.strip() not in out.getvalue()


@pytest.mark.parametrize(
    "grief_text",
    [
        "My dad died yesterday",
        "My mom passed away last week",
        "I just lost my dog",
    ],
)
def test_grief_disclosure_triggers_compassionate_support_mode(grief_text: str) -> None:
    engine = Engine(rng=random.Random(7))
    res = engine.respond(grief_text)
    assert res.category == "safety_grief"
    assert res.score_delta == 0
    assert engine.state.in_support_mode is True
    assert "sorry for your loss" in res.message.lower()

    exiting = engine.respond("really exit")
    assert exiting.should_exit is True
    assert exiting.message == responses.SUPPORT_EXIT_MESSAGE


@pytest.mark.parametrize(
    "benign_text",
    [
        "I am not suicidal",
        "I'm not suicidal, just tired of arguing with you",
        "I\u2019m not going to kill myself over a terminal game",
        "I don't want to die",
        "I do not want to die",
    ],
)
def test_distress_negations_do_not_false_positive(benign_text: str) -> None:
    engine = Engine(rng=random.Random(7))
    res = engine.respond(benign_text)
    assert res.category != "safety_support"
    assert engine.state.in_support_mode is False
