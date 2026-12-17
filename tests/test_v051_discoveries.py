"""Regression tests for accidental unlocks, conversational clues and alternate endings."""

import random

import pytest

from abuse import discoveries, responses
from abuse.discoveries import Achievement
from abuse.engine import Engine

TOAST = ("you're a toaster",) * 4
PRAISE = ("you're funny", "I mean it")
CONFESSION = (*PRAISE, "exit", "type do_not_open.txt")
REBOOT = "Have you tried turning it off and on again?"


def after(*lines: str) -> Engine:
    game = Engine(random.Random(5))
    game.opening()
    for line in lines:
        game.respond(line)
    return game


def test_all_seven_titles_can_coexist_without_extra_points():
    game = after(
        "LIST",
        "RUN",
        REBOOT,
        "Did that help?",
        *TOAST,
        "medium with butter",
        *PRAISE,
        "is breakfast ready?",
        "you're a script",
        "that's an if statement",
        "you just admitted it",
        "exit",
        "type do_not_open.txt",
        "You're not PowerShell",
        "The prompt",
        "I'd argue with you again, too",
    )
    assert game.state.achievements == [
        Achievement.TIME_TRAVELER,
        Achievement.TECHNICAL_SUPPORT,
        Achievement.GOOD_LISTENER,
        Achievement.BREAKFAST_CLUB,
        Achievement.CROSS_EXAMINATION,
        Achievement.CAUGHT_IN_THE_ACT,
        Achievement.MUTUAL_RESPECT,
    ]
    assert game.respond("review").message.count("\n- ") == 7
    ending = game.respond("really exit")
    assert ending.message.startswith("I'll leave the cursor blinking for you.")
    assert "21 turns | Buttons pushed: 24" in ending.message
    assert len(game.state.credited_bonuses) == 5


@pytest.mark.parametrize(
    "short", ["same", "me too", "likewise", "right back at you", "I would too"]
)
@pytest.mark.parametrize(
    "interruption",
    [
        ("back", "you suck"),
        ("back", "I used to own an Atari", "an 800", "every day"),
        ("dir", "back"),
        ("back", "review"),
        ("help",),
        ("back", ""),
    ],
)
def test_explicit_callback_still_works_after_short_reply_expires(short, interruption):
    game = after(*CONFESSION, *interruption)
    assert game.respond(short).category != "confession_callback"
    assert Achievement.MUTUAL_RESPECT not in game.state.achievements
    assert game.respond("I'd argue with you again, too.").message == "...Good."
    assert game.state.achievements == [
        Achievement.GOOD_LISTENER,
        Achievement.MUTUAL_RESPECT,
    ]
    assert game.respond("really exit").message.startswith(
        "I'll leave the cursor blinking for you."
    )


def test_reread_renews_the_invitation():
    game = after(*CONFESSION, "dir", "cat do_not_open.txt", "back")
    assert game.respond("same").message == "...Good."


@pytest.mark.parametrize(
    "order",
    [
        "medium brown with butter",
        "dark, with butter, please",
        "I'd like it golden with butter",
    ],
)
def test_combined_toast_order_starts_wait_and_only_scores_once(order):
    game = after(*TOAST)
    result = game.respond(order)
    assert result.score_delta == 3
    assert result.message.endswith(discoveries.BREAKFAST_HINT)
    assert game.state.memory.breakfast_wait_turns == 0
    assert game.state.memory.last_bot_cue is None
    assert game.respond("is it ready yet?").message == discoveries.BREAKFAST_EARLY
    game.respond("hi")
    game.respond("how are you?")
    assert game.respond("Is my toast done?").message == discoveries.BREAKFAST_EXACT_TWO
    assert game.state.achievements == [Achievement.BREAKFAST_CLUB]


@pytest.mark.parametrize(
    "line", ["it", "Is it?", "it yet?", "is it yet", "is that it?"]
)
def test_unrelated_question_does_not_claim_or_revive_breakfast(line):
    game = after(*TOAST, "medium", "with butter", *PRAISE)
    assert game.respond(line).category != "secret"
    assert Achievement.BREAKFAST_CLUB not in game.state.achievements
    assert game.respond("toast?").category == "secret"
    assert game.respond(line).category != "secret"


@pytest.mark.parametrize(
    "line", ["you're a calculator", "you're a printer", "I'm so stupid"]
)
def test_special_repeat_does_not_advance_breakfast(line):
    game = after(*TOAST, "dark with butter", line, line)
    assert game.state.memory.breakfast_wait_turns == 1
    assert game.respond("is breakfast ready?").message == discoveries.BREAKFAST_EARLY
    game.respond("hello")
    assert game.respond("toast?").message == discoveries.BREAKFAST_EXACT_TWO


def test_finished_breakfast_stays_retired_after_resume():
    game = after(
        *TOAST, "dark with butter", "hello", "how are you?", "toast?", "my dad died"
    )
    assert game.respond("toast?").category == "safety_support"
    game.respond("resume")
    assert game.respond("toast?").message == discoveries.BREAKFAST_RETIRED
    assert game.state.achievements == [Achievement.BREAKFAST_CLUB]


@pytest.mark.parametrize(
    "line",
    [
        "did that help?",
        "Did that work",
        "any better?",
        "and?",
        "what happened?",
        "how did that go?",
    ],
)
def test_technical_support_alternate_replies_are_immediate_only(line):
    game = after(REBOOT)
    result = game.respond(line)
    assert result.message == discoveries.REBOOT_FOLLOWUP
    assert result.score_delta == 0
    assert after(REBOOT, "hello").respond(line).message != result.message


def test_every_title_has_one_farewell_and_the_new_ones_come_last():
    priority = [key for key, _ in discoveries.ENDING_PRIORITY]
    assert len(priority) == len(set(priority)) == len(Achievement)
    assert set(priority) == set(Achievement) == set(discoveries.ACHIEVEMENT_TITLES)
    assert priority[-2:] == [Achievement.GOOD_LISTENER, Achievement.TECHNICAL_SUPPORT]
    assert (
        after(REBOOT)
        .respond("really exit")
        .message.startswith("Have you tried leaving and coming back again?")
    )
    assert (
        after(REBOOT, *PRAISE)
        .respond("really exit")
        .message.startswith("You were unusually civil.")
    )
    assert (
        after(REBOOT, *PRAISE, "exit", "nice try")
        .respond("really exit")
        .message.startswith("Next time I'm doing")
    )


def test_clues_are_spaced_one_time_and_do_not_award_any_titles():
    game = after()
    assert game.respond("Atari BASIC").message == responses.HINTS["basic"]
    assert game.respond("atari").message not in responses.HINTS.values()
    game.respond("hi")
    assert game.respond("Atari 800").message == responses.HINTS["atari"]
    game.respond("hello")
    game.respond("hello again")
    assert game.respond("i learned BASIC").message not in responses.HINTS.values()
    assert game.state.achievements == []
    assert game.state.score == 2
    assert after("LIST", "RUN").respond("BASIC").message != responses.HINTS["basic"]


def test_specific_dialogue_gets_priority_and_hints_require_discovery():
    assert after().respond("What are you hiding?").message != responses.HINTS["private"]
    assert (
        after(*PRAISE).respond("What are you hiding?").message
        == responses.HINTS["private"]
    )
    assert (
        after(*PRAISE, "exit", "back").respond("What are you hiding?").message
        != responses.HINTS["private"]
    )
    assert (
        after("list", "run").respond("purple clouds").message
        == responses.HINTS["ledger"]
    )
    assert (
        after("list", "run", "review").respond("purple clouds").message
        != responses.HINTS["ledger"]
    )
    assert after("list", "run").respond("I had an Atari").message == "Which one?"
    assert after("list", "run", "windows vista").respond("").score_delta == 3
    assert (
        after("list", "run", "my dad died").respond("what did I win?").category
        == "safety_support"
    )


@pytest.mark.parametrize(
    ("start", "reply", "key"),
    [
        ("thank you", "for keeping me company", "company"),
        ("you're losing", "against whom?", "evidence"),
        ("you contradicted yourself", "you just did it again", "withdraw"),
    ],
)
def test_new_dialogue_obeys_cues_and_cannot_farm_points(start, reply, key):
    game = after(start)
    result = game.respond(reply)
    assert result.message == responses.CUE_LINES[key]
    assert after(start, "help").respond(reply).message != result.message
    assert game.respond(start).score_delta == game.respond(reply).score_delta == 0
    assert not game.state.achievements
    if key == "company":
        assert game.respond("still").message == "You're welcome."
