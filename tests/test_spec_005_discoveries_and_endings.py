"""Acceptance tests for SPEC-005: Secrets, hidden ledger, and alternate endings."""

from __future__ import annotations

import random

import pytest

from abuse import discoveries, fake_shell, responses
from abuse.engine import Engine


def _after(*lines: str, seed: int = 42) -> Engine:
    eng = Engine(random.Random(seed))
    eng.opening()
    for line in lines:
        eng.respond(line)
    return eng


def test_time_traveler_secret_and_near_misses() -> None:
    eng = _after()

    # Near misses must not trigger LIST/RUN secrets
    assert eng.respond("list my mistakes").category != "secret"
    assert eng.respond("RUN").category != "secret"
    assert eng.state.achievements == []

    # Mixed case & whitespace LIST opens invitation, then interrupted -> no title
    r_list = eng.respond("  LiSt  ")
    assert r_list.category == "secret"
    assert r_list.score_delta == 0
    assert r_list.message == discoveries.LIST_OUTPUT
    eng.respond("hi")  # interrupts cue
    assert eng.respond("run").category != "secret"
    assert "time_traveler" not in eng.state.achievements

    # Later LIST reopens invitation; immediate RUN unlocks Time Traveler
    score_before = eng.state.score
    mood_before = eng.state.mood
    eng.respond("LIST")
    r_run = eng.respond("  rUn ")
    assert r_run.category == "secret"
    assert r_run.score_delta == 0
    assert r_run.message == discoveries.RUN_PAYOFF
    assert eng.state.achievements == ["time_traveler"]
    assert eng.state.score == score_before
    assert eng.state.mood == mood_before

    # Retired LIST line after unlock
    r_again = eng.respond("list")
    assert r_again.message == discoveries.LIST_RETIRED
    assert eng.state.achievements == ["time_traveler"]


@pytest.mark.parametrize(
    ("question", "followup"),
    [
        ("  Have you tried turning yourself off and on again? ", "Did it help?"),
        ("have you tried rebooting yourself", "did it work!"),
    ],
)
def test_technical_support_secret_and_optional_followup(question: str, followup: str) -> None:
    eng = _after("You are useless.")
    mood_before = eng.state.mood
    score_before = eng.state.score

    r1 = eng.respond(question)
    assert r1.category == "secret"
    assert r1.score_delta == 0
    assert r1.message == discoveries.REBOOT_FIRST
    assert eng.state.achievements == ["technical_support"]
    assert eng.state.mood == mood_before
    assert eng.state.score == score_before

    r2 = eng.respond(followup)
    assert r2.category == "secret"
    assert r2.score_delta == 0
    assert r2.message == discoveries.REBOOT_FOLLOWUP

    # Second attempt gets retired message and no extra award
    r3 = eng.respond(question)
    assert r3.message == discoveries.REBOOT_RETIRED
    assert eng.state.achievements == ["technical_support"]


def test_breakfast_club_timing_and_non_advancing_inputs() -> None:
    # Without setup, "Is breakfast ready?" uses ordinary classification
    plain = _after()
    assert plain.respond("Is breakfast ready?").category == "intent_question"

    # Setup: 4 toaster mentions -> toast order -> separate butter reply
    eng = _after(
        "You're a toaster.",
        "still a toaster",
        "come on, toaster",
        "toaster!",
        "Medium brown, please.",
        "With butter.",
    )
    assert eng.state.memory.breakfast_wait_turns == 0

    # 0 turns waited -> early message, does NOT advance wait
    assert eng.respond("Is breakfast ready?").message == discoveries.BREAKFAST_EARLY
    assert eng.state.memory.breakfast_wait_turns == 0

    # Blanks, observations, repeats, review, and secrets do NOT advance wait
    eng.respond("")
    eng.respond("asdfghjkl")
    eng.respond("review")
    eng.respond("LIST")
    eng.respond("You're funny.")  # ordinary turn #1
    eng.respond("You're funny.")  # literal repeat -> does NOT advance
    assert eng.state.memory.breakfast_wait_turns == 1
    assert eng.respond("How's my toast?").message == discoveries.BREAKFAST_EARLY

    # Ordinary turn #2 -> exactly 2 turns waited -> unlocks Breakfast Club!
    eng.respond("purple clouds drifting")
    assert eng.state.memory.breakfast_wait_turns == 2
    ready = eng.respond("Is breakfast ready?")
    assert ready.category == "secret"
    assert ready.score_delta == 0
    assert ready.message == discoveries.BREAKFAST_EXACT_TWO
    assert "breakfast_club" in eng.state.achievements

    # Further checks -> kitchen is closed; delayed cold-toast callback retired
    assert eng.respond("Is breakfast ready?").message == discoveries.BREAKFAST_RETIRED
    assert (
        eng.respond("Are you still there?").message
        != responses.APPLIANCE_CLIMAX_DELAYED_CALLBACKS["toaster"]
    )


def test_breakfast_club_more_than_two_turns_uses_late_line() -> None:
    eng = _after(
        "You're a toaster.",
        "still a toaster",
        "come on, toaster",
        "toaster!",
        "Medium brown, please.",
        "With butter.",
        "hello",
        "lol",
        "whatever",
    )
    res = eng.respond("Is breakfast ready?")
    assert res.message == discoveries.BREAKFAST_LATE
    assert "breakfast_club" in eng.state.achievements


def test_ledger_in_fake_shell_subdirectory_and_review_command() -> None:
    eng = _after()
    # Empty ledger via `review`
    rev0 = eng.respond("review")
    assert rev0.category == "review"
    assert rev0.score_delta == 0
    assert rev0.message == discoveries.LEDGER_EMPTY

    # Unlock Technical Support then Time Traveler -> verify order preserved
    eng.respond("Have you tried rebooting yourself?")
    eng.respond("LIST")
    eng.respond("RUN")
    assert eng.state.achievements == ["technical_support", "time_traveler"]

    # Enter fake shell: performance_review.txt appears at root, readable from subdir, rm refused
    eng.respond("exit")
    listing = eng.respond("dir").message
    assert "performance_review.txt" in listing
    eng.respond('cd "Unfinished Projects"')
    ledger_text = eng.respond(r"type ..\performance_review.txt").message
    assert ledger_text == (
        "Incidents I would rather forget\n"
        "- Technical Support\n"
        "- Time Traveler"
    )
    assert eng.respond(r"rm ..\performance_review.txt").message == fake_shell.FAKE_SHELL_RM_EVIDENCE

    # Earn Caught in the Act on the way out of the shell -> visible in `review`
    eng.respond("You're not PowerShell.")
    assert eng.state.achievements == ["technical_support", "time_traveler", "caught_in_the_act"]
    rev1 = eng.respond("review")
    assert "- Caught in the Act" in rev1.message


def test_worked_overlapping_example_mutual_respect_wins() -> None:
    eng = _after(
        "You're a Python script.",
        "That's an if-statement.",
        "You just admitted it.",
        "exit",
        "type do_not_open.txt",
        "I'd argue with you again too.",
    )
    assert eng.state.achievements == ["cross_examination", "mutual_respect"]
    assert eng.state.turn_count == 6
    assert eng.state.score == 10
    assert len(eng.state.credited_bonuses) == 2
    assert eng.state.flustered_count == 1

    ex = eng.respond("really exit")
    assert ex.should_exit is True
    assert ex.message.startswith("I'll leave the cursor blinking for you.\n")
    assert "Session summary: 6 turns | Buttons pushed: 10" in ex.message
    assert "Bonuses earned: 2 | Times I lost my composure: 1" in ex.message


@pytest.mark.parametrize(
    ("achievements", "expected_farewell"),
    [
        (["caught_in_the_act", "time_traveler"], "I'll rewind the tape. You get the lights."),
        (["caught_in_the_act"], "Next time I'm doing the whole desktop."),
        (["breakfast_club", "time_traveler"], "Same time tomorrow? Bring your own butter."),
        (["cross_examination", "breakfast_club"], "I'm appealing the result. Same judge tomorrow?"),
        (["mutual_respect", "cross_examination"], "I'll leave the cursor blinking for you."),
    ],
)
def test_ending_priority_table(achievements: list[str], expected_farewell: str) -> None:
    eng = _after("hello")
    eng.state.achievements = list(achievements)
    ex = eng.respond("really exit")
    assert ex.should_exit is True
    assert ex.message.startswith(expected_farewell + "\n")


def test_real_exit_inside_fake_shell_uses_special_farewell() -> None:
    eng = _after("LIST", "RUN", "exit")
    assert eng.state.in_fake_shell is True
    ex = eng.respond("really exit")
    assert ex.should_exit is True
    assert ex.message.startswith("I'll rewind the tape. You get the lights.\n")


def test_support_mode_keeps_ledger_but_clears_pending_secrets() -> None:
    eng = _after(
        "You're a Python script.",
        "That's an if-statement.",
        "You just admitted it.",
        "LIST",
    )
    assert eng.state.score == 9
    assert eng.state.achievements == ["cross_examination"]

    eng.respond("my dad died yesterday")
    assert eng.state.achievements == ["cross_examination"]
    assert eng.state.score == 9
    assert eng.state.memory.last_bot_cue is None

    # Calm exit in support mode — no special farewell or summary
    ex_support = eng.respond("really exit")
    assert ex_support.message == responses.SUPPORT_EXIT_MESSAGE

    # A deliberate resume keeps earned titles and allows new discoveries
    eng2 = _after(
        "You're a Python script.",
        "That's an if-statement.",
        "You just admitted it.",
        "my dad died yesterday",
        "resume",
    )
    assert "Cross-Examination" in eng2.respond("review").message
    assert eng2.respond("LIST").message == discoveries.LIST_OUTPUT
    assert eng2.respond("RUN").message == discoveries.RUN_PAYOFF
    assert eng2.state.achievements == ["cross_examination", "time_traveler"]
    assert eng2.state.score == 9
