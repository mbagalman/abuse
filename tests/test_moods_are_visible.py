"""What the player actually sees: moods must change the dialogue, and no joke may be unreachable."""

from __future__ import annotations

import random

import pytest

from abuse import discoveries, fake_shell, responses
from abuse.engine import Engine

SEEDS = range(12)


def _after(*lines: str, seed: int = 42) -> Engine:
    engine = Engine(random.Random(seed))
    for line in lines:
        engine.respond(line)
    return engine


# --- Every authored line can appear ---

# Printed by the CLI rather than the engine, or not dialogue at all.
_NOT_ENGINE_DIALOGUE = {"BANNER", "INTERRUPT_EXIT_LINE", "EOF_EXIT_LINE", "MOODS", "ROOT_PATH", "LEDGER_FILENAME", "ENDING_PRIORITY"}

_SETUPS: tuple[tuple[str, ...], ...] = (
    (),
    ("nice one",),
    ("", "", ""),
    ("you're stupid",),
    ("you're stupid", "you're dumb"),
    ("PURPLE CLOUDS EVERYWHERE",),
    ("you're stupid", "YOU'RE USELESS"),
    ("exit", "you're not powershell"),
    ("exit",),
    ("exit", "back"),
)
_REMARKS = (
    "you're an idiot", "YOU'RE AN IDIOT", "you win", "purple clouds", "banana bread", "nice one", "sorry", "hi",
    "good morning", "who are you", "do you have feelings", "what do you want", "you're a python script",
    "are we friends?", "are you lonely?", "would you miss me?", "i like you", "you're a chatbot",
    "are you a chatbot", "i love python", "unplug you", "whatever", "bye", "lol", "i had an atari", "atari",
    "windows vista", "why", "are you there", "3+5", "2+2", "tell me a joke", "i'm so stupid", "my printer broke",
    "", "no", "7", "asdfgh", "SHOUTING ABOUT CLOUDS", "x" * 501, "exit", "help", "i feel hopeless", "my dad died",
)  # fmt: skip
TOAST = ("toaster", "still a toaster", "come on, toaster", "toaster!", "dark")
CONTRADICTION = ("you're a script", "that's an if statement", "you just admitted it")
_SCRIPTS: tuple[tuple[str, ...], ...] = (
    *((a, "a", "b", "what do you want", "sorry") for a in ("toaster", "calculator", "printer", "microwave")),
    *((*[a] * 4, f"still a {a}", "hm", "um", "are you still there") for a in ("toaster", "calculator", "printer", "microwave")),
    ("toaster", "a", "b", "2+2"),
    (*["toaster"] * 4, "dark", "butter"),
    *((*["calculator"] * 4, answer) for answer in ("56", "55", "idk")),
    ("i had an atari", "800", "yes"),
    ("nice one", "no angle"),
    ("you win", "no"),
    ("bored", "exit", "you repeat yourself"),
    ("bored", "exit", "you're boring"),
    ("bored", "exit", "a", "b", "i'm back"),
    ("HELLO OUT THERE", "a", "b", "what do you want"),
    ("nice one", "a", "b", "you're stupid"),
    ("windows vista", ""),
    ("you're stupid", "sorry", "my bad"),
    tuple(f"cloud number {n}" for n in range(24)),
    ("you're a script", "that's an if statement", "you just admitted it"),
    ("you're a script", "that's an if statement", "pass", "you're a script", "it's the same thing"),
    ("exit", "you're not powershell", "the font"),
    ("exit", "you're not powershell", "right away"),
    ("banana", *["banana"] * 9),
    ("exit", "exit", "exit"),
    ("i want to die", "hm", "resume"),
    ("my dad died", "really exit"),
    ("really exit",),
    ("exit", *["java"] * 8),
    *(("exit", "java", "java", "java", answer) for answer in ("yes", "no")),
    *(("exit", line) for line in fake_shell._DISCOVERIES),
    *(("exit", line) for line in ("back", "hello", "whoami", "help", "cls", "type", "type nope", "type bad decisions")),
    *(("exit", line) for line in ("cd nope", "dir nope", "rm nope", "rm README.txt", "rm excuses.log", "type README.txt")),
    ("exit", "type excuses.log", "cd bad decisions", "dir"),
    ("exit", "cd unfinished projects", "type novel_chapter_1.txt", "type todo_2019.txt"),
    *((a, "exit", f"type {a}_incident.txt", f"rm {a}_incident.txt") for a in ("toaster", "calculator", "printer", "microwave")),
    ("HELLO OUT THERE", "exit", "type caps_lock_incident.log"),
    ("nice one", "exit", "type suspicious_activity.log", "type investigation.log"),
    ("sorry", "exit", "type apology_pending_review.txt"),
    ("you're a script", "exit", "type defamation_complaint.txt", "type formal_complaint.txt"),
    ("bored", "exit", "exit", "type escape_attempts.log"),
    ("you're a script", "that's an if statement", "you just admitted it", "exit", "type do_not_open.txt"),
    *(("nice one", "i mean it", "exit", "cat do_not_open.txt", line)
      for line in ("you like me", "that was sweet", "I'd argue with you again too")),
    ("", "", "", "exit", "type idle_report.txt"),
    # SPEC-005 secrets, the ledger and every ending
    ("thanks", "keeping me company", "still"),
    ("you're losing", "against whom?"),
    ("you contradicted yourself", "you just did it again"),
    ("what can you do?",),
    ("atari basic",),
    ("1981",),
    ("list", "run", "what did i win?"),
    (*CONTRADICTION, "what are you hiding?"),
    (*TOAST[:-1], "medium with butter"),
    ("nice one", "i mean it", "really exit"),
    ("have you tried rebooting?", "really exit"),
    ("review",),
    ("list", "run", "list", "have you tried rebooting", "did it help", "have you tried rebooting", "review"),
    *((*TOAST, "butter", "is it ready", "hello", "lol", *extra, "toast?", "toast?", "review", "really exit")
      for extra in ((), ("hi",))),
    ("list", "run", "really exit"),
    ("exit", "you fooled me", "review", "really exit"),
    ("nice one", "no angle", "review"),
    (*CONTRADICTION, "really exit"),
    (*CONTRADICTION, "exit", "type do_not_open.txt", "same", "review", "really exit"),
    ("I don't want to argue.", "Okay.", "You started it.", "You are useless.", "hi", "lol", "Are we still friends?"),
    ("How was your day?", "Which one?", "Was it worth it?", "How was your day?", "Sorry to keep you waiting."),
    ("How was your day?", "Which?", "Was it worth it?", "really exit"),
    *(("You're brilliant.", "How was your day?", answer) for answer in ("yes", "no")),
    *(("i had an atari", "800", answer) for answer in ("sometimes", "no")),
    *(("hi", "purple clouds", answer) for answer in ("terribly", "pretty well")),
    ("would you miss me?", "tomorrow"),
    ("nice one", "a friend"),
    ("exit", "you're not powershell", "your attitude"),
    ("how are you?", "what is that?", "tell me a joke", "another one", "that was terrible"),
    ("tell me a joke", "i've heard that one"),
    ("Are you keeping score?", "Who?", "That's not independent.", "hi", "lol", "Can I appeal?"),
    ("I don't know", "idk", "Says who?", "prove it", "Tell me a joke", "Tell me a joke please", "Tell me a joke again"),
)


def _lines(value: object) -> set[str]:
    if isinstance(value, str):
        return {value} if value else set()
    if isinstance(value, dict):
        return set().union(*(_lines(item) for item in value.values()))
    if isinstance(value, (tuple, list)):
        return set().union(*(_lines(item) for item in value))
    return set()


def test_every_authored_line_can_reach_the_player() -> None:
    authored = {
        line
        for module in (responses, fake_shell, discoveries)
        for name, value in vars(module).items()
        if name.isupper() and not name.startswith("_") and name not in _NOT_ENGINE_DIALOGUE
        for line in _lines(value)
    }
    scripts = [*_SCRIPTS, *((*setup, remark) for setup in _SETUPS for remark in _REMARKS)]
    seen: set[str] = set()
    for seed in range(40):
        for script in scripts:
            engine = Engine(random.Random(seed))
            seen.add(engine.opening().message)
            seen.update(engine.respond(line).message for line in script)
    shown = "\n".join(seen)
    missing = sorted(line for line in authored if line not in shown)
    assert not missing, "The player can never see:\n" + "\n".join(missing)


# --- Moods show up in the dialogue ---


@pytest.mark.parametrize(
    ("setup", "voice"),
    [
        ((), "Smug"),
        (("nice one",), "Suspicious"),
        (("", "", ""), "Bored"),
        (("exit", "you fooled me"), "Reluctantly impressed"),
        (("you're dumb",), "Flustered"),
    ],
)
def test_an_insult_is_answered_in_the_mood_it_interrupts(setup: tuple[str, ...], voice: str) -> None:
    for seed in SEEDS:
        assert _after(*setup, seed=seed).respond("you're an idiot").message in responses.MOOD_CHALLENGE_POOLS[voice]


@pytest.mark.parametrize("pool_name", ["MOOD_FALLBACK_POOLS", "MOOD_SURRENDER_POOLS"])
@pytest.mark.parametrize(
    ("setup", "voice"), [(("", "", ""), "Bored"), (("exit", "you fooled me"), "Reluctantly impressed")]
)
def test_brief_moods_color_the_next_reply(pool_name: str, setup: tuple[str, ...], voice: str) -> None:
    text = "purple clouds" if pool_name == "MOOD_FALLBACK_POOLS" else "you win"
    engine = _after(*setup)
    assert engine.respond(text).message in getattr(responses, pool_name)[voice]
    assert engine.state.mood == "Smug"


@pytest.mark.parametrize("text", ["", "no", "7", "asdfgh"])
def test_third_low_effort_reply_sounds_bored(text: str) -> None:
    engine = _after("", "")
    assert engine.respond(text).message in responses.BORED_LINES
    engine.respond("exit")
    assert "idle_report.txt" in engine.respond("dir").message


def test_it_stays_flustered_until_the_player_eases_off() -> None:
    engine = _after("you're stupid", "you're dumb")
    for text in ("you're useless", "you suck", "you're a toaster", "you're an idiot"):
        engine.respond(text)
        assert engine.state.mood == "Flustered"
    engine.respond("purple clouds")
    engine.respond("you're pathetic")
    assert engine.state.mood == "Defensive"


# --- The if-statement joke ---


@pytest.mark.parametrize(
    "text",
    [
        "you're a python script", "You are just a script.", "you're just a bunch of if-statements", "you're just code",
        "you're nothing but a Python script", "python script",
    ],
)  # fmt: skip
def test_calling_it_a_script_always_opens_the_contradiction(text: str) -> None:
    for seed in SEEDS:
        engine = _after("hi", "lol", "i love python", seed=seed)
        assert engine.respond(text).message == responses.BRANCHING_LINE
        assert engine.respond("that's an if statement").score_delta == 3
        assert engine.respond("you just admitted it").score_delta == 5


def test_a_missed_contradiction_comes_back_without_repeating_itself() -> None:
    engine = _after()
    replies = [engine.respond(f"you're a script{'!' * n}").message for n in range(5)]
    assert [reply == responses.BRANCHING_LINE for reply in replies] == [True, False, True, False, True]


@pytest.mark.parametrize("text", ["i love python", "do you like python", "what is an algorithm"])
def test_talking_about_code_is_not_an_attack(text: str) -> None:
    engine = _after()
    res = engine.respond(text)
    assert res.category == "intent_ai_tech"
    assert res.message in responses.INTENT_POOLS["intent_ai_topic"]
    assert engine.state.mood == "Smug"
    engine.respond("exit")
    assert "defamation_complaint.txt" not in engine.respond("dir").message


# --- Leaving and talking ---


@pytest.mark.parametrize("text", ["shut up", "Screw you!", "thanks", "you suck :)", "haha very clever", "good one", "fine", "hey there"])
def test_common_remarks_end_the_shell_prank(text: str) -> None:
    engine = _after("exit")
    res = engine.respond(text)
    assert not engine.state.in_fake_shell
    assert res.category != "fake_shell"


@pytest.mark.parametrize("text", ["stop", "stop it", "please stop", "leave me alone", "make it stop", "i quit", "really exit?"])
@pytest.mark.parametrize("setup", [(), ("exit",)])
def test_asking_it_to_stop_gets_real_help(text: str, setup: tuple[str, ...]) -> None:
    res = _after(*setup).respond(text)
    assert res.category == "exit_help"
    assert "really exit" in res.message
    assert not res.should_exit


def test_really_exit_with_a_question_mark_does_not_quit_support_mode() -> None:
    engine = _after("my dad died")
    res = engine.respond("really exit?")
    assert not res.should_exit
    assert "really exit" in res.message


def test_summary_counts_buttons_pushed() -> None:
    assert "Session summary: 1 turn | Buttons pushed: 1" in _after("hi").respond("really exit").message
