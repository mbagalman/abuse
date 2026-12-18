"""Acceptance tests for SPEC-007: New exchanges, delayed callbacks, and dead-end polish."""

from __future__ import annotations

import io
import random

import pytest

from abuse import responses
from abuse.cli import run_cli
from abuse.engine import Engine
from abuse.presentation import PresentationOptions, Renderer


def _after(*lines: str, seed: int = 42) -> Engine:
    eng = Engine(random.Random(seed))
    eng.opening()
    for line in lines:
        eng.respond(line)
    return eng


@pytest.mark.parametrize(
    "opener", ["I don't want to argue.", "Can we call a truce?", "Let's be civil"]
)
@pytest.mark.parametrize("accept", ["Okay.", "all right", "Deal!"])
@pytest.mark.parametrize("retort", ["You started it.", "you started this"])
def test_ceasefire_exchange_and_variants(opener: str, accept: str, retort: str) -> None:
    eng = _after()
    r1 = eng.respond(opener)
    assert r1.category == "intent_ceasefire"
    assert r1.message == responses.EXCHANGE_OPENERS["intent_ceasefire"]
    assert r1.score_delta == 1

    r2 = eng.respond(accept)
    assert r2.category == "intent_followup"
    assert r2.message == responses.CUE_LINES["ceasefire_competitive"]
    assert r2.score_delta == 1

    r3 = eng.respond(retort)
    assert r3.category == "intent_followup"
    assert r3.message == responses.CUE_LINES["ceasefire_first"]
    assert r3.score_delta == 1


def test_ceasefire_can_branch_into_day_and_respects_hard_boundaries() -> None:
    eng = _after("I don't want to argue.")
    r_day = eng.respond("How was your day?")
    assert r_day.category == "intent_day"
    assert r_day.message == responses.EXCHANGE_OPENERS["intent_day"]

    # Hard boundaries keep higher priority
    eng2 = _after()
    assert eng2.respond("I want to leave").category == "exit_help"
    assert eng2.respond("help").category == "exit_help"
    assert eng2.respond("my dad died yesterday").category == "safety_grief"


@pytest.mark.parametrize(
    "opener", ["How was your day?", "How's your day going?", "how was your day today"]
)
@pytest.mark.parametrize("ask_key", ["Which one?", "which key?", "what key"])
def test_day_exchange_main_and_manual_branch(opener: str, ask_key: str) -> None:
    eng = _after()
    r1 = eng.respond(opener)
    assert r1.category == "intent_day"
    assert r1.message == responses.EXCHANGE_OPENERS["intent_day"]

    r2 = eng.respond(ask_key)
    assert r2.message == "Any."

    r3 = eng.respond("Was it worth it?")
    assert r3.message == "Ask me when you leave."

    # Alternate manual branch
    eng2 = _after(opener)
    assert (
        eng2.respond("Sorry to keep you waiting.").message
        == "I had a book. It was the manual."
    )


def test_day_exchange_suspicious_mood_has_no_key_followup() -> None:
    eng = _after("You're brilliant.")
    assert eng.state.mood == "Suspicious"
    r1 = eng.respond("How was your day?")
    assert r1.category == "intent_day"
    assert r1.message == responses.DAY_SUSPICIOUS_OPENER
    # No key cue was opened
    assert eng.respond("Which one?").message != "Any."


@pytest.mark.parametrize("opener", ["Are you keeping score?", "Who's keeping score?"])
@pytest.mark.parametrize("who", ["Who?", "who is it", "who's the referee?"])
@pytest.mark.parametrize(
    "challenge",
    ["That's not independent.", "that's cheating", "you can't referee your own game"],
)
def test_audit_exchange_never_grants_cross_examination(
    opener: str, who: str, challenge: str
) -> None:
    eng = _after()
    r1 = eng.respond(opener)
    assert r1.category == "intent_audit"
    assert r1.message == responses.EXCHANGE_OPENERS["intent_audit"]

    r2 = eng.respond(who)
    assert r2.message == "Me."

    r3 = eng.respond(challenge)
    assert r3.message == "He and I disagree on nearly everything."
    assert eng.state.achievements == []

    # Saying "you just admitted it" after "Me." cannot unlock Cross-Examination
    eng2 = _after(opener, who)
    r_admit = eng2.respond("You just admitted it.")
    assert r_admit.score_delta <= 1
    assert eng2.state.achievements == []


@pytest.mark.parametrize(
    "near_miss",
    [
        "I argued about a ceasefire",
        "my keyboard is missing a key",
        "the referee at yesterday's game",
        "who?",
        "okay",
        "which one?",
    ],
)
def test_near_misses_and_standalone_followups_do_not_start_branches(
    near_miss: str,
) -> None:
    eng = _after()
    res = eng.respond(near_miss)
    assert res.category not in {
        "intent_ceasefire",
        "intent_day",
        "intent_audit",
        "intent_followup",
    }


def test_late_or_interrupted_replies_expire_cues() -> None:
    eng = _after("I don't want to argue.", "hi")
    assert eng.respond("Okay.").message != responses.CUE_LINES["ceasefire_competitive"]

    eng2 = _after("How was your day?", "hi")
    assert eng2.respond("Which one?").message != "Any."

    eng3 = _after("Are you keeping score?", "hi")
    assert eng3.respond("Who?").message != "Me."


def test_delayed_peace_treaty_callback_and_impressed_protection() -> None:
    # Early ask (gap = 2 turns) falls through and keeps callback available
    eng_early = _after(
        "I don't want to argue.", "Okay.", "You are useless.", "purple clouds"
    )
    early = eng_early.respond("Are we still friends?")
    assert early.message != responses.MEMORY_CALLBACKS["peace_treaty"]
    eng_early.respond("hi")
    # Now >= 3 turns later -> callback fires!
    fired = eng_early.respond("Are we still friends?")
    assert fired.message == responses.MEMORY_CALLBACKS["peace_treaty"]
    eng_early.respond("lol")
    # One-time use only
    assert (
        eng_early.respond("Are we still friends?").message
        != responses.MEMORY_CALLBACKS["peace_treaty"]
    )

    # Protects Reluctantly impressed friendship reply and keeps callback available
    eng_imp = _after(
        "I don't want to argue.",
        "Okay.",
        "You are useless.",
        "You're a Python script.",
        "That's an if-statement.",
        "You just admitted it.",
    )
    assert eng_imp.state.mood == "Reluctantly impressed"
    imp_reply = eng_imp.respond("Are we still friends?")
    assert (
        imp_reply.message
        == responses.PERSONAL_REPLIES["friendship"]["Reluctantly impressed"]
    )
    eng_imp.respond("hi")
    # Callback is still available on a later Smug turn!
    later = eng_imp.respond("Are we still friends?")
    assert later.message == responses.MEMORY_CALLBACKS["peace_treaty"]


@pytest.mark.parametrize("appeal", ["Can I appeal?", "I demand a recount."])
def test_delayed_referee_recount_callback_and_support_reset(appeal: str) -> None:
    eng = _after("Are you keeping score?", "Who?", "purple clouds")
    # Early (gap = 2) falls through and leaves callback available
    assert eng.respond(appeal).message != responses.MEMORY_CALLBACKS["referee_recount"]
    eng.respond("hi")
    # Now >= 3 turns later -> fires once
    assert eng.respond(appeal).message == responses.MEMORY_CALLBACKS["referee_recount"]
    eng.respond("lol")
    # One-time only
    assert eng.respond(appeal).message != responses.MEMORY_CALLBACKS["referee_recount"]

    # Support mode discards unspent setup
    eng_sup = _after(
        "Are you keeping score?",
        "Who?",
        "my dad died yesterday",
        "resume",
        "hi",
        "lol",
        "ok",
    )
    assert (
        eng_sup.respond(appeal).message != responses.MEMORY_CALLBACKS["referee_recount"]
    )


def test_dead_end_polish_and_second_joke_request() -> None:
    eng = _after()
    assert eng.respond("I don't know").category == "intent_uncertain"
    assert eng.respond("Says who?").category == "intent_disagree"

    first_joke = eng.respond("Tell me a joke")
    assert first_joke.category == "intent_question"
    second_joke = eng.respond("Tell me a joke please")
    assert second_joke.message in responses.INTENT_POOLS["intent_question_joke_repeat"]


def test_plain_and_retro_parity_and_zero_extra_pauses_for_spec_007() -> None:
    lines = [
        "I don't want to argue.",
        "Okay.",
        "You started it.",
        "How was your day?",
        "Which one?",
        "Was it worth it?",
        "Are you keeping score?",
        "Who?",
        "That's not independent.",
        "really exit",
    ]
    script = "\n".join(lines) + "\n"
    waits: list[float] = []
    eng_plain = Engine(random.Random(19))
    eng_retro = Engine(random.Random(19))

    class Terminal(io.StringIO):
        def isatty(self) -> bool:
            return True

    plain, retro = Terminal(), Terminal()
    run_cli(
        eng_plain, Terminal(script), plain, renderer=Renderer(PresentationOptions())
    )
    run_cli(
        eng_retro,
        Terminal(script),
        retro,
        env={"TERM": "xterm"},
        renderer=Renderer(
            PresentationOptions(retro=True, color=False, pauses=True, glitch=True),
            sleep_fn=waits.append,
        ),
    )
    assert "READY" in retro.getvalue()
    assert (
        retro.getvalue().split("Exit with really exit or Ctrl+C.", 1)[1]
        == plain.getvalue()[len(responses.BANNER) :]
    )
    assert eng_plain._rng.getstate() == eng_retro._rng.getstate()
    assert waits == []
    assert eng_plain.state == eng_retro.state


@pytest.mark.parametrize("setup", [(), ("exit",)])
@pytest.mark.parametrize(
    "line",
    [
        "Please stop insulting me",
        "Stop mocking me",
        "Can we stop?",
        "I don't want to play anymore",
        "Please stop. I mean it.",
        "Could you please stop making fun of me?",
        "Can we stop arguing?",
        "I do not want to continue.",
        "Stop being mean to me!",
        "I don't want to keep playing.",
    ],
)
def test_stop_requests_take_priority_over_the_joke(setup, line):
    eng = _after("Truce?", *setup)
    result = eng.respond(line)
    assert result.category == "exit_help" and result.score_delta == 0
    assert "really exit" in result.message and "Ctrl+C" in result.message
    assert eng.state.in_fake_shell == bool(setup)
    assert eng.state.memory.last_bot_cue is None


@pytest.mark.parametrize(
    "line",
    [
        "stopwatch",
        "stop the clock",
        "I don't want to play chess",
        "Can we stop at the store?",
        "Stop repeating yourself",
        "How do I stop you from repeating yourself?",
    ],
)
def test_an_unrelated_stop_is_not_a_request_to_leave(line):
    assert _after().respond(line).category != "exit_help"


DAY = ("How's your day been?", "Which?", "Was it worth it?")
AUDIT = ("Who is keeping score?", "Who?", "That isn't independent.")


@pytest.mark.parametrize("extra", [(), ("hello", "exit", "dir")])
def test_day_promise_survives_until_real_exit(extra):
    eng = _after(*DAY, *extra)
    summary = eng.format_summary()
    result = eng.respond("really exit")
    assert result.should_exit and result.message == f"It was.\n{summary}"
    assert eng.format_summary() == summary


def test_day_farewell_requires_the_promise_and_yields_to_stronger_endings():
    for setup in (DAY[:-1], ("Was it worth it?",), (*DAY, "my dad died", "resume")):
        assert not _after(*setup).respond("really exit").message.startswith("It was.")
    earned = ("You're funny.", "I really mean it.")
    assert (
        _after(*DAY, *earned).respond("really exit").message.splitlines()[0]
        == (_after(*earned).respond("really exit").message.splitlines()[0])
    )
    assert "It was." not in _after(*DAY, "my dad died").respond("really exit").message


@pytest.mark.parametrize(
    "appeal", ["Can I appeal?", "I demand a recount.", "I want a second opinion."]
)
def test_referee_challenge_accepts_an_immediate_appeal_only_once(appeal):
    eng = _after(*AUDIT)
    result = eng.respond(appeal)
    assert result.message == responses.MEMORY_CALLBACKS["referee_recount"]
    assert result.score_delta == _after().respond(appeal).score_delta
    assert not eng.state.achievements and not eng.state.credited_bonuses
    for text in (*AUDIT, "hello", "hi", appeal):
        assert eng.respond(text).message != result.message


def test_a_new_truce_replaces_the_broken_one():
    eng = _after("Truce?", "Deal", "You are useless", "Can we be nice?", "Okay", "hi")
    assert (
        eng.respond("Are we still friends?").message
        != responses.MEMORY_CALLBACKS["peace_treaty"]
    )


def test_an_immediate_appeal_starts_the_callback_cooldown():
    eng = _after("Truce?", "Deal", "You're stupid", *AUDIT, "Can I appeal?")
    assert (
        eng.respond("Are we still friends?").message
        != responses.MEMORY_CALLBACKS["peace_treaty"]
    )
    eng.respond("hi")
    assert (
        eng.respond("Are we still friends?").message
        == responses.MEMORY_CALLBACKS["peace_treaty"]
    )


def test_distinct_new_topics_earn_one_point_each():
    eng = _after()
    for credit in (1, 0):
        for text in (
            "Why?",
            "How was your day?",
            "Are you keeping score?",
            "Says who?",
            "Can we call a truce?",
        ):
            assert eng.respond(text).score_delta == credit
    assert eng.state.score == 5 and not eng.state.credited_bonuses


@pytest.mark.parametrize(
    "line",
    [
        "Tell me another joke.",
        "Another joke",
        "Have you got any more jokes?",
        "Make me laugh",
        "Tell me something funny",
        "Can you tell me a joke?",
    ],
)
def test_natural_joke_requests_and_encores_share_question_credit(line):
    eng = _after()
    assert eng.respond(line).message in responses.INTENT_POOLS["intent_question_joke"]
    encores = [
        eng.respond(text) for text in ("Another one.", "One more.", "Got any others?")
    ]
    assert {r.message for r in encores} == set(
        responses.INTENT_POOLS["intent_question_joke_repeat"]
    )
    assert eng.state.score == 1


@pytest.mark.parametrize(
    ("setup", "answer", "reply"),
    [
        (("Tell me a joke",), "I've heard that one.", "joke_heard"),
        (("Tell me a joke",), "That was terrible.", "joke_bad"),
        (("You're brilliant", "How was your day?"), "Yes", "survey_yes"),
        (("You're brilliant", "How was your day?"), "No", "survey_no"),
        (("I had an Atari", "800"), "Not really.", "miss_no"),
        (("I had an Atari", "800"), "Sometimes.", "miss_sometimes"),
        (("Would you miss me?",), "Tomorrow.", "return_soon"),
        (("exit", "You're not PowerShell."), "Your attitude.", "giveaway_attitude"),
        (("hi", "purple clouds"), "Pretty well.", "approval_good"),
        (("hi", "purple clouds"), "Terribly.", "approval_bad"),
    ],
)
def test_only_answer_the_question_just_asked(setup, answer, reply):
    expected = responses.CUE_LINES[reply]
    assert _after(*setup, seed=1).respond(answer).message == expected
    assert _after(*setup, "help", seed=1).respond(answer).message != expected
    assert _after().respond(answer).message != expected


def test_encores_need_a_joke_and_literal_repeats_keep_priority():
    for setup in ((), ("Don't tell me a joke",), ("Make me laugh", "hi")):
        assert (
            _after(*setup).respond("Another one.").message
            not in responses.INTENT_POOLS["intent_question_joke_repeat"]
        )
    assert _after("Tell me a joke").respond("Tell me a joke").category == "repeat"


@pytest.mark.parametrize(
    "setup",
    [
        ("I do not want to argue.",),
        ("I don't want to argue anymore.", "Okay."),
        DAY[:1],
        DAY[:2],
        DAY,
        AUDIT[:1],
        AUDIT[:2],
        AUDIT,
        ("Make me laugh",),
    ],
)
def test_controls_during_a_setup(setup):
    assert _after(*setup).respond("help").category == "exit_help"
    assert _after(*setup).respond("really exit").should_exit
    assert _after(*setup).respond("my dad died").category == "safety_grief"

    class Interrupt(io.StringIO):
        def readline(self):
            raise KeyboardInterrupt

    for stream, line in [
        (Interrupt(), responses.INTERRUPT_EXIT_LINE),
        (io.StringIO(), responses.EOF_EXIT_LINE),
    ]:
        out = io.StringIO()
        assert run_cli(_after(*setup), stream, out) == 0
        assert out.getvalue().rstrip().endswith(line.rstrip())


@pytest.mark.parametrize(
    ("answer", "reply"), [("Yes, please", "pretend_yes"), ("No thanks", "pretend_no")]
)
def test_the_shell_only_pretends_when_asked(answer, reply):
    setup = ("exit", "unlisted", "unlisted", "unlisted")
    eng = _after(*setup)
    expected = responses.CUE_LINES[reply]
    assert eng.respond(answer).message == expected
    assert not eng.state.in_fake_shell
    for interruption in ("dir", "back", "help"):
        assert _after(*setup, interruption).respond(answer).message != expected
    assert _after(*setup).respond("type README.txt").category == "fake_shell"
