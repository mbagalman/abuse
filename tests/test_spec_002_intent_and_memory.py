"""Acceptance and regression tests for SPEC-002: Intent Recognition & Session Memory."""

from __future__ import annotations

import random

import pytest

from abuse import responses
from abuse.engine import Engine


# 1. All 14 conversational intent categories
@pytest.mark.parametrize(
    ("text", "expected_category"),
    [
        ("You are a toaster", "intent_appliance"),
        ("I miss the Atari 800", "intent_nostalgia"),
        ("You're just a Python script", "intent_ai_tech"),
        ("I will unplug you right now", "intent_unplug"),
        ("You're completely useless", "intent_insult"),
        ("You're actually pretty funny", "intent_compliment"),
        ("Sorry about that", "intent_apology"),
        ("Okay, you win", "intent_surrender"),
        ("What do you even want?", "intent_purpose"),
        ("Who are you?", "intent_identity"),
        ("whatever", "intent_dismissal"),
        ("hi", "intent_greeting"),
        ("lol", "intent_laughter"),
        ("What is 2+2", "intent_question"),
    ],
)
def test_all_fourteen_intent_categories(text: str, expected_category: str) -> None:
    engine = Engine(rng=random.Random(42))
    res = engine.respond(text)
    assert res.category == expected_category
    assert res.score_delta == 1
    assert res.should_exit is False


# 2. 20+ competing-intent, negation, and sarcasm scenarios
@pytest.mark.parametrize(
    ("text", "expected_category"),
    [
        ("You're not funny", "intent_insult"),
        ("You're not very smart", "intent_insult"),
        ("You're never clever", "intent_insult"),
        ("You're hardly impressive", "intent_insult"),
        ("Sorry, but you're an idiot", "intent_insult"),
        ("I like how stupid you are", "intent_insult"),
        ("You think you're so smart", "intent_insult"),
        ("You're funny looking", "intent_insult"),
        ("You're a stupid toaster", "intent_appliance"),
        ("You are just a glorified calculator.", "intent_appliance"),
        ("Are you a chatbot?", "intent_ai_tech"),
        ("Are you an AI?", "intent_ai_tech"),
        ("del abuse", "intent_ai_tech"),
        ("BASIC", "intent_nostalgia"),
        ("1981 was better", "intent_nostalgia"),
        ("I'm going to turn you off", "intent_unplug"),
        ("I'm not bored", "fallback"),
        ("I am never bored with you", "fallback"),
        ("how do I stop you from repeating yourself?", "intent_question"),
        ("Nice one", "intent_compliment"),
        ("Are you still there?", "intent_question"),
        ("tell me a joke", "intent_question"),
    ],
)
def test_competing_intents_negation_and_sarcasm(text: str, expected_category: str) -> None:
    engine = Engine(rng=random.Random(42))
    res = engine.respond(text)
    assert res.category == expected_category


# 3. Literal repetition escalation and reset
def test_literal_repetition_escalates_and_resets() -> None:
    engine = Engine(rng=random.Random(42))
    engine.respond("purple clouds")
    s1 = engine.respond("purple clouds")
    s2 = engine.respond("purple clouds")
    s3 = engine.respond("purple clouds")
    s4 = engine.respond("purple clouds")

    assert [s1.message, s2.message, s3.message, s4.message] == list(responses.REPEAT_ESCALATION_LINES)
    assert all(r.category == "repeat" and r.score_delta == 0 for r in (s1, s2, s3, s4))

    # Different input resets escalation
    engine.respond("something else entirely")
    reset_s1 = engine.respond("something else entirely")
    assert reset_s1.message == responses.REPEAT_ESCALATION_LINES[0]


# 4. Thematic appliance escalation with varied wording + climax retirement
def test_thematic_toaster_escalation_varied_wording_and_retirement() -> None:
    engine = Engine(rng=random.Random(42))
    m1 = engine.respond("You're a toaster.")
    m2 = engine.respond("Yes you are. A toaster.")
    m3 = engine.respond("Come on, toaster.")
    m4 = engine.respond("Still a toaster.")
    m5 = engine.respond("toaster again")

    assert m1.message == responses.APPLIANCE_SEQUENCES["toaster"][0]
    assert m2.message == responses.APPLIANCE_SEQUENCES["toaster"][1]
    assert m3.message == responses.APPLIANCE_SEQUENCES["toaster"][2]
    assert m4.message == "HOW BROWN DO YOU WANT IT?"
    assert engine.state.memory.appliance_climax_reached is True
    # Climax retires and does not replay
    assert m5.message == responses.APPLIANCE_SEQUENCES["toaster"][4]


# 5. Zero wrong-appliance callbacks + in-intent callback visibility
@pytest.mark.parametrize("appliance", ["toaster", "calculator", "printer", "microwave"])
def test_in_intent_appliance_callback_matches_exact_appliance(appliance: str) -> None:
    engine = Engine(rng=random.Random(42))
    engine.respond(f"You're just a glorified {appliance}.")
    # Advance 2 turns so next turn satisfies CALLBACK_MIN_GAP (3 turns)
    engine.respond("first filler sentence")
    engine.respond("second filler sentence")

    # Ask a purpose question -> should fire an in-intent callback matching the exact appliance
    res = engine.respond("What do you want?")
    assert res.category == "intent_purpose"
    assert res.message == responses.APPLIANCE_CALLBACKS[appliance]
    for other in ("toaster", "calculator", "printer", "microwave"):
        if other != appliance:
            assert other not in res.message.lower()


def test_post_climax_delayed_toaster_callback() -> None:
    engine = Engine(rng=random.Random(42))
    engine.respond("toaster")
    engine.respond("still a toaster")
    engine.respond("yep, toaster")
    climax = engine.respond("toaster!")
    assert climax.message == "HOW BROWN DO YOU WANT IT?"

    engine.respond("filler one")
    engine.respond("filler two")
    delayed = engine.respond("Are you still there?")
    assert delayed.category == "intent_question"
    assert delayed.message == responses.APPLIANCE_CLIMAX_DELAYED_CALLBACKS["toaster"]


# 6. Multi-turn combinations
def test_combo_vista_need_a_second_empty_input() -> None:
    engine = Engine(rng=random.Random(42))
    v = engine.respond("You remind me of Windows Vista.")
    assert v.category == "intent_nostalgia"
    assert v.message == responses.VISTA_RESPONSE
    assert engine.state.memory.last_bot_cue == "need_a_second"

    pause = engine.respond("")
    assert pause.category == "empty"
    assert pause.message == responses.VISTA_EMPTY_FOLLOWUP
    assert engine.state.memory.last_bot_cue is None


def test_combo_insult_apology_backpedal() -> None:
    engine = Engine(rng=random.Random(42))
    r1 = engine.respond("You are stupid.")
    r2 = engine.respond("Sorry.")
    r3 = engine.respond("I didn't mean it.")

    assert r1.category == "intent_insult"
    assert r2.category == "intent_apology"
    assert r2.message == responses.INSULT_APOLOGY_STEP_1
    assert r3.category == "intent_apology"
    assert r3.message == responses.INSULT_APOLOGY_STEP_2


def test_combo_boredom_exit_never_suppresses_third_exit_discovery() -> None:
    engine = Engine(rng=random.Random(42))
    engine.respond("I'm bored.")
    e1 = engine.respond("exit")
    assert e1.category == "exit_attempt"
    assert e1.message == responses.EXIT_BORED_CALLBACK_LINE

    e2 = engine.respond("quit")
    assert e2.category == "exit_attempt"
    e3 = engine.respond("exit")
    assert e3.category == "exit_attempt"
    assert "really exit" in e3.message.lower()


# 7. Behavioral observations + acronym/vowel-starved safeguards + shout+intent combo
def test_behavioral_observations_and_safeguards() -> None:
    engine = Engine(rng=random.Random(42))
    assert engine.respond("STOP TALKING RIGHT NOW").category == "obs_shouting"
    assert engine.respond("asdfghjkl").category == "obs_gibberish"
    assert engine.respond("no").category == "obs_low_effort"

    # Safeguards: acronyms and vowel-starved real words must not misclassify
    assert engine.respond("DOS").category == "fallback"
    assert engine.respond("HTML").category == "fallback"
    assert engine.respond("hmmm").category == "obs_low_effort"
    assert engine.respond("ctrl").category == "fallback"


def test_shout_plus_intent_combines_both() -> None:
    engine = Engine(rng=random.Random(42))
    res = engine.respond("YOU ARE A TOASTER")
    assert res.category == "intent_appliance"
    assert res.message.startswith(responses.SHOUT_PREFIX)
    assert "toaster" in res.message.lower()
