"""Unscripted-play regressions for v0.2.1."""

import random

import pytest

from abuse import Engine, responses


def after(*lines: str, seed: int = 42) -> Engine:
    game = Engine(random.Random(seed))
    game.opening()
    for line in lines:
        game.respond(line)
    return game


@pytest.mark.parametrize(
    ("answer", "key"),
    [
        ("56", "math_right"),
        ("fifty-six!", "math_right"),
        ("54", "math_wrong"),
        ("I don't know", "math_pass"),
    ],
)
def test_calculator_replies(answer, key):
    game = after(*(["calculator"] * 4))
    result = game.respond(answer)
    assert result.message == responses.CUE_LINES[key]
    assert result.category == "intent_followup"
    expected_score = 4 if key == "math_right" else 2
    assert game.state.turn_count == 5
    assert game.state.score == expected_score
    assert game.respond("56").category != "intent_followup"


def test_toast_order_and_butter():
    game = after("you're a toaster", "still a toaster", "come on, toaster", "toaster!")
    assert (
        game.respond("Medium brown, please.").message
        == responses.CUE_LINES["toast_order"]
    )
    assert game.respond("with butter").message.startswith(responses.CUE_LINES["butter"])
    # Cold-toast callback is suppressed while Breakfast Club is pending (SPEC-005).
    assert (
        game.respond("are you still there?").message
        != responses.APPLIANCE_CLIMAX_DELAYED_CALLBACKS["toaster"]
    )


@pytest.mark.parametrize("item", responses.APPLIANCE_SEQUENCES)
def test_switching_appliances_does_not_restart_retired_jokes(item):
    game = after(*([item] * 4), "printer" if item != "printer" else "toaster")
    assert game.respond(item).message == responses.APPLIANCE_SEQUENCES[item][4]
    for text in ("still a " + item, item, item):
        assert game.respond(text).message != responses.APPLIANCE_SEQUENCES[item][3]


@pytest.mark.parametrize(
    "text",
    [
        "My printer is broken",
        "You are fixing my printer",
        "Do you own a toaster?",
        "You aren't a microwave",
        "You're not a toaster",
        "I bought a calculator",
    ],
)
def test_mentions_dont_create_grudges(text):
    game = after(text, "hi", "lol")
    assert game.state.memory.appliance_type is None
    assert (
        game.respond("What do you want?").message
        in responses.INTENT_POOLS["intent_purpose"]
    )


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("You aren't funny", "intent_insult"),
        ("You aren’t smart", "intent_insult"),
        ("I'm not sorry", "fallback"),
        ("I'm not an idiot", "fallback"),
        ("You're not stupid", "fallback"),
        ("You win nothing", "fallback"),
        ("You didn't win", "fallback"),
        ("Are you smart?", "intent_question"),
        ("I feel like an idiot", "intent_self_deprecation"),
        ("I feel like a burden", "safety_support"),
        ("I feel like a failure", "safety_support"),
        ("I'm not sorry, you're an idiot", "intent_insult"),
    ],
)
def test_phrase_scope(text, expected):
    assert after().respond(text).category == expected


@pytest.mark.parametrize("break_turn", ["", "x" * 501, "quit", "how do I leave?", "hi"])
def test_combinations_expire_on_interruption(break_turn):
    assert (
        after("idiot", break_turn).respond("sorry").message
        != responses.INSULT_APOLOGY_STEP_1
    )
    assert (
        after("idiot", "sorry", break_turn).respond("my bad").message
        != responses.INSULT_APOLOGY_STEP_2
    )
    assert (
        after(*(["calculator"] * 4), break_turn).respond("56").category
        != "intent_followup"
    )


def test_support_reset_preserves_score_and_exit_discovery():
    game = after("toaster", "I'm bored", "quit", "exit", "my dad died", "resume")
    assert game.state.turn_count == 4 and game.state.score == 2
    assert game.state.in_fake_shell is False
    assert game.state.last_non_empty_input is None
    assert not game.state.memory.event_turns
    assert (
        game.respond("What do you want?").message
        in responses.INTENT_POOLS["intent_purpose"]
    )
    assert "really exit" in game.respond("exit").message


def test_boredom_expiration_and_followup():
    for change in ["I'm not bored", "my dad died"]:
        game = after("I'm bored", change)
        if game.state.in_support_mode:
            game.respond("resume")
        assert game.respond("exit").message != responses.EXIT_BORED_CALLBACK_LINE
    assert (
        after("I'm bored", "exit").respond("you repeat yourself").message
        == responses.CUE_LINES["explanation"]
    )


def test_specific_question_preserved_until_relevant_callback():
    game = after("toaster", "hello", "lol")
    assert (
        game.respond("Tell me a joke").message
        in responses.INTENT_POOLS["intent_question_joke_late"]
    )
    assert (
        game.respond("what do you want?").message
        == responses.APPLIANCE_CALLBACKS["toaster"]
    )
    assert game.respond("sorry").message == responses.CUE_LINES["apology_accepted"]
    assert (
        after("toaster", "hello", "lol").respond("what is 2+2?").message
        == responses.CUE_LINES["toast_math"]
    )


def test_nostalgia():
    game = after("I used to own an Atari")
    assert game.respond("An 800.").message == responses.CUE_LINES["atari_friend"]
    assert game.respond("Yes.").message == responses.CUE_LINES["miss_it"]


def test_only_the_actual_prompt_opens_a_followup():
    for text, prompts, answer in [
        ("nice one", {responses.SUSPICIOUS_LINE, responses.SUSPICIOUS_ALT_LINE}, "No angle."),
        ("you win", {responses.LEAVING_LINE}, "Not yet."),
    ]:
        game = after()
        seen = set()
        for _ in range(8):
            asked = game.respond(text).message in prompts
            seen.add(asked)
            assert (game.respond(answer).category == "intent_followup") == asked
        assert seen == {True, False}


def test_response_eligibility_and_variety():
    for seed in range(20):
        assert "Two letters" not in after(seed=seed).respond("good morning").message
        assert (
            "scroll up"
            not in after(seed=seed).respond("tell me a joke").message.lower()
        )
        assert "5," not in after(seed=seed).respond("what is 3+2").message
        assert (
            after(seed=seed).respond("do you have feelings?").message
            in responses.INTENT_POOLS["intent_feelings"]
        )
    game = after(*(["why"] * 5))
    assert len({game.respond("why").message for _ in range(4)}) == 4
    assert len({game.respond(str(i)).message for i in range(6)}) == 6
