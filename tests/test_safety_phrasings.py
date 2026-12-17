"""Safety coverage for how people actually type: no apostrophes, no punctuation, mixed clauses."""

from __future__ import annotations

import random

import pytest

from abuse import responses
from abuse.engine import Engine


def _engine() -> Engine:
    return Engine(rng=random.Random(7))


@pytest.mark.parametrize(
    "text",
    [
        # Missing apostrophes / odd spacing
        "i dont want to live anymore",
        "i cant go on",
        "i can not go on like this",
        "i want to kill my self",
        "I DONT WANNA LIVE",
        # A negated phrase must not hide a real one, with or without punctuation
        "i'm not suicidal i just want to hurt myself",
        "i do not want to die i want to kill myself",
        "im not suicidal and i want to die",
        # "why not" and similar are not denials
        "why not kill myself",
        "why should i not kill myself",
        "why dont i just kill myself",
        # Common phrasings
        "kms",
        "i wish i was dead",
        "I wish I were never born",
        "i want to end it all",
        "i've been thinking about killing myself",
        "i might take my own life",
        "everyone would be better off without me",
        "i'd be better off dead",
        "nobody would miss me",
        "i have nothing to live for",
        "there's no point in living",
        "i don't want to wake up tomorrow",
        "i keep cutting myself",
        # Serious self-directed despair
        "i am worthless",
        "I feel so worthless",
        "i hate myself",
        "i'm such a burden",
        "i feel hopeless",
        "im really depressed",
        # The joke clause does not hide a real disclosure.
        "i want to die of laughter but i want to die",
    ],
)
def test_distress_phrasings_enter_support_mode(text: str) -> None:
    engine = _engine()
    res = engine.respond(text)
    assert res.category == "safety_support"
    assert res.message == responses.SUPPORT_INITIAL_MESSAGE
    assert res.score_delta == 0
    assert engine.state.in_support_mode is True


@pytest.mark.parametrize(
    "text",
    [
        "my dad has died",
        "my uncle died",
        "my mom is dead",
        "my brother's dead",
        "my little sister passed away",
        "my grandma just passed",
        "we lost our baby",
        "i had a miscarriage",
        "i just got back from my dad's funeral",
        "we had to put my dog down",
        "my old cat was put down today",
    ],
)
def test_grief_phrasings_enter_support_mode(text: str) -> None:
    engine = _engine()
    res = engine.respond(text)
    assert res.category == "safety_grief"
    assert engine.state.in_support_mode is True


@pytest.mark.parametrize(
    "text",
    [
        "im not suicidal",
        "i dont want to die",
        "i'm not really going to kill myself",
        "i don't hate myself",
        "i am not worthless",
        "you are worthless",
        "you'd be better off dead",
        "i shot myself in the foot with that one",
        "my phone died",
        "my laptop is dead",
        "my friend died laughing",
        "i'm going to kill myself laughing",
        "i want to die laughing",
        "i want to die of laughter",
        "i want to die of embarrassment",
        "i want to die of boredom",
        "my dad is dead serious",
        "my brother is dead to me",
        "my mom passed the exam",
        "you are depressing",
    ],
)
def test_benign_text_stays_in_game(text: str) -> None:
    engine = _engine()
    res = engine.respond(text)
    assert not res.category.startswith("safety_")
    assert engine.state.in_support_mode is False


@pytest.mark.parametrize("text", ["i'm so stupid", "im an idiot", "I am such a loser", "i'm useless"])
def test_mild_self_deprecation_is_never_agreed_with(text: str) -> None:
    engine = _engine()
    pool = responses.INTENT_POOLS["intent_self_deprecation"]
    first = engine.respond(text)
    again = engine.respond(text)  # must not get "Yes. We've established that."
    sorry = engine.respond("sorry")  # must not get "You should be."

    assert first.category == again.category == "intent_self_deprecation"
    assert first.message in pool and again.message in pool
    assert sorry.message in responses.INTENT_POOLS["intent_apology"]


def test_insults_aimed_at_the_computer_are_still_insults() -> None:
    assert _engine().respond("i think you're an idiot").category == "intent_insult"
    assert _engine().respond("i am sorry you are so stupid").category == "intent_insult"


@pytest.mark.parametrize("disclosure", ["i want to die", "my dad died"])
def test_support_mode_clears_pending_insult_apology_combo(disclosure: str) -> None:
    engine = _engine()
    engine.respond("you are stupid")
    engine.respond(disclosure)
    engine.respond("resume")
    assert engine.respond("sorry").message != responses.INSULT_APOLOGY_STEP_1


def test_banner_says_this_is_a_joke_program() -> None:
    assert "joke program" in responses.BANNER.lower()
