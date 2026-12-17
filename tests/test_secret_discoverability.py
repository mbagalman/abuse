"""Secrets must accept the ways players actually phrase them, and titles survive support mode."""

from __future__ import annotations

import random

import pytest

from abuse import discoveries, responses
from abuse.engine import Engine

TOAST = ("you're a toaster", "still a toaster", "come on, toaster", "toaster!", "medium brown, please")
CONTRADICTION = ("you're a python script", "that's an if-statement", "you just admitted it")


def _after(*lines: str, seed: int = 42) -> Engine:
    engine = Engine(random.Random(seed))
    engine.opening()
    for line in lines:
        engine.respond(line)
    return engine


@pytest.mark.parametrize(
    "question",
    [
        "have you tried turning it off and on again?",
        "Have you tried turning yourself off and back on again?",
        "have you tried turning it on and off again",
        "did you try turning it off and on again",
        "try turning it off and on again",
        "turn yourself off and on again",
        "have you tried rebooting?",
        "have you tried restarting yourself",
        "Have you tried rebooting yourself!",
    ],
)
def test_technical_support_accepts_the_classic_phrasings(question: str) -> None:
    engine = _after()
    res = engine.respond(question)
    assert res.message == discoveries.REBOOT_FIRST
    assert engine.state.achievements == ["technical_support"]


@pytest.mark.parametrize("text", ["have you tried turning off the lights", "restarting my laptop fixed it", "reboot"])
def test_technical_support_near_misses(text: str) -> None:
    assert _after().respond(text).category != "secret"


@pytest.mark.parametrize("command", ["RUN!", "run.", "  Run?  ", "RUN;"])
def test_run_ignores_punctuation_like_other_commands(command: str) -> None:
    engine = _after("LIST")
    assert engine.respond(command).message == discoveries.RUN_PAYOFF
    assert engine.state.achievements == ["time_traveler"]


def test_list_with_punctuation_also_works() -> None:
    assert _after().respond("LIST!").message == discoveries.LIST_OUTPUT


def test_butter_hints_that_breakfast_is_coming() -> None:
    engine = _after(*TOAST)
    res = engine.respond("with butter")
    assert res.message == f"{responses.CUE_LINES['butter']} {discoveries.BREAKFAST_HINT}"
    assert engine.state.memory.breakfast_wait_turns == 0


@pytest.mark.parametrize(
    "check",
    [
        "is breakfast ready",
        "is my toast ready?",
        "is my toast done",
        "where's my toast",
        "wheres my toast?",
        "how's my toast",
        "is breakfast done?",
        "where's breakfast",
        "can i have my toast",
        "is it ready yet?",
        "breakfast?",
        "toast?",
    ],
)
def test_breakfast_accepts_natural_checks(check: str) -> None:
    engine = _after(*TOAST, "with butter", "hello there", "you're funny")
    assert engine.respond(check).message == discoveries.BREAKFAST_EXACT_TWO
    assert "breakfast_club" in engine.state.achievements


def test_breakfast_checks_mean_nothing_without_a_setup() -> None:
    engine = _after()
    for check in ("is it ready yet?", "toast?", "where's my toast"):
        assert engine.respond(check).category != "secret"
    assert engine.state.achievements == []


@pytest.mark.parametrize("route", [CONTRADICTION, ("nice one", "no angle")])
def test_private_file_appears_even_if_the_player_keeps_talking(route: tuple[str, ...]) -> None:
    if route[0] == "nice one":
        seed = next(
            s for s in range(200)
            if _after("nice one", seed=s).state.memory.last_bot_cue == "suspicious"
        )  # fmt: skip
    else:
        seed = 42
    engine = _after(*route, "hello", "lol", "purple clouds", "exit", seed=seed)
    assert "do_not_open.txt" in engine.respond("dir").message
    assert engine.respond("type do_not_open.txt").message == "I'd argue with this one again."


def test_private_file_needs_an_impressed_moment() -> None:
    assert "do_not_open.txt" not in _after("hello", "you're stupid", "exit").respond("dir").message


@pytest.mark.parametrize(
    "reply",
    [
        "I'd argue with you again too.",
        "me too",
        "same",
        "same here",
        "likewise",
        "ditto",
        "i would too",
        "I'd argue with you again",
        "i would argue with you again",
        "the feeling is mutual",
        "right back at you",
    ],
)
@pytest.mark.parametrize("where", ["shell", "after_shell"])
def test_returning_the_sentiment_earns_mutual_respect(reply: str, where: str) -> None:
    lines = [*CONTRADICTION, "exit", "type do_not_open.txt"]
    if where == "after_shell":
        lines.append("back")
    engine = _after(*lines)
    res = engine.respond(reply)
    assert res.message == responses.CONFESSION_REPLIES["mutual"]
    assert "mutual_respect" in engine.state.achievements


def test_support_mode_keeps_earned_titles() -> None:
    engine = _after("LIST", "RUN", *CONTRADICTION)
    titles = list(engine.state.achievements)
    assert titles == ["time_traveler", "cross_examination"]

    engine.respond("i'm going to kill myself laughing")
    assert engine.state.achievements == titles
    # No title, report or special farewell while support mode is on.
    assert engine.respond("review").category == "safety_support"
    assert engine.respond("really exit").message == responses.SUPPORT_EXIT_MESSAGE


def test_after_resume_the_ledger_and_special_ending_return() -> None:
    engine = _after("LIST", "RUN", "my dad died", "resume")
    assert discoveries.ACHIEVEMENT_TITLES["time_traveler"] in engine.respond("review").message
    assert engine.respond("really exit").message.startswith("I'll rewind the tape.")


def test_support_still_cancels_pending_secrets() -> None:
    engine = _after(*TOAST, "with butter", "LIST", "my dad died", "resume")
    assert engine.respond("RUN").category != "secret"
    assert engine.respond("is breakfast ready").category != "secret"
