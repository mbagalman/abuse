"""Regressions from the v0.3.0 review: ordinary phrasings the first patterns got wrong."""

from __future__ import annotations

import io
import random
import re
from pathlib import Path

import pytest

from abuse import fake_shell, responses
from abuse.cli import run_cli
from abuse.engine import Engine

SPECS = Path(__file__).parent.parent / "specs"


def _after(*lines: str, seed: int = 42) -> Engine:
    engine = Engine(random.Random(seed))
    for line in lines:
        engine.respond(line)
    return engine


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        # Feelings are not self-insults
        ("i feel terrible", "safety_support"),
        ("I feel really awful", "safety_support"),
        ("i feel like garbage", "safety_support"),
        ("i've been feeling miserable", "safety_support"),
        ("i'm broken", "safety_support"),
        ("i feel terrible about calling you stupid", "intent_apology"),
        ("i feel bad about that", "intent_apology"),
        ("i feel so stupid", "intent_self_deprecation"),
        # Appliance insults in ordinary wording
        ("you are such a toaster", "intent_appliance"),
        ("you're literally a toaster", "intent_appliance"),
        ("you're nothing but a toaster", "intent_appliance"),
        ("you overpriced calculator", "intent_appliance"),
        ("you smug little toaster", "intent_appliance"),
        ("you're one sad microwave", "intent_appliance"),
        ("you're no better than a toaster", "intent_appliance"),
        ("you're not just a toaster", "intent_appliance"),
        ("you're as dumb as my toaster", "intent_appliance"),
        ("my toaster is smarter than you", "intent_appliance"),
        ("what are you, a toaster?", "intent_appliance"),
        ("you're not a toaster, you're a printer", "intent_appliance"),
        # Appliances that are just appliances
        ("you're not a toaster", "intent_appliance_topic"),
        ("you're not a broken toaster", "intent_appliance_topic"),
        ("do you like toasters", "intent_appliance_topic"),
        ("you have a nice toaster", "intent_appliance_topic"),
        ("are you connected to a printer", "intent_appliance_topic"),
        ("are you using my printer", "intent_appliance_topic"),
        ("i think you should see my new microwave", "intent_appliance_topic"),
        # Words that only look like keyboard smashing
        ("I own property", "fallback"),
        ("liberty or death", "fallback"),
        ("that was bad!!!!!", "fallback"),
        ("noooooo way", "fallback"),
        ("uiopuiop", "obs_gibberish"),
        ("aaaaaaaa", "obs_gibberish"),
        # Words with more than one meaning
        ("you have no respect", "intent_insult"),
        ("show some respect", "fallback"),
        ("i respect you", "intent_compliment"),
        ("that's basic decency", "fallback"),
        ("i learned basic", "intent_nostalgia"),
        ("are you sure?", "intent_question"),
        ("are you ok", "intent_question"),
        # Leaving
        ("i want to leave", "exit_help"),
        ("I want to quit this game", "exit_help"),
        ("let me leave", "exit_help"),
        ("can i go now?", "exit_help"),
        ("how do I exit this stupid thing", "exit_help"),
        ("help", "exit_help"),
        ("how do i get out of debt", "not_exit_help"),
        ("how do i quit smoking", "not_exit_help"),
        ("i want to leave my job", "not_exit_help"),
    ],
)
def test_ordinary_phrasings(text: str, expected: str) -> None:
    category = _after().respond(text).category
    if expected == "not_exit_help":
        assert category in {"fallback", "intent_question"}
    else:
        assert category == expected


def test_appliance_grudge_is_the_one_used_as_an_insult() -> None:
    engine = _after("you're not a toaster, you're a printer")
    assert engine.state.memory.appliance_type == "printer"


@pytest.mark.parametrize("text", ["exit", "quit", "exit 0", "exit()", "Exit.", "logout"])
def test_exit_in_the_shell_breaks_character_and_returns_to_chat(text: str) -> None:
    engine = _after("exit", "cd Bad Decisions")
    res = engine.respond(text)
    assert res.category == "exit_attempt"
    assert res.message.startswith(fake_shell.FAKE_SHELL_EXIT_MOCK)
    assert engine.prompt == "> "
    assert engine.state.fake_shell_cwd == ()
    assert "really exit" in engine.respond("exit").message  # third attempt


@pytest.mark.parametrize("text", ["resume", "back", "play", "RESUME."])
def test_asking_to_return_works(text: str) -> None:
    engine = _after("exit")
    assert engine.respond(text).message in fake_shell.FAKE_SHELL_RETURN_LINES
    assert engine.prompt == "> "


@pytest.mark.parametrize(
    ("text", "category"),
    [
        ("hello", "intent_greeting"),
        ("you're a toaster", "intent_appliance"),
        ("you suck", "intent_insult"),
        ("why are you like this", "intent_question"),
        ("i hate this", "fallback"),
    ],
)
def test_talking_to_the_shell_returns_to_chat_and_gets_answered(text: str, category: str) -> None:
    engine = _after("exit")
    res = engine.respond(text)
    first, rest = res.message.split("\n", 1)
    assert first in fake_shell.FAKE_SHELL_BREAK_LINES
    assert rest
    assert (res.category, res.score_delta) == (category, 1)
    assert engine.prompt == "> "


@pytest.mark.parametrize(
    "text",
    ["python script.py", "echo hi", "where python", "git commit -m 'stupid bug'", "Get-Process", "2+2", "ipconfig", ""],
)
def test_real_looking_commands_stay_in_the_shell(text: str) -> None:
    engine = _after("exit")
    assert engine.respond(text).category == "fake_shell"
    assert engine.state.in_fake_shell


def test_shell_prank_runs_once_per_session() -> None:
    engine = _after("exit", "resume")
    assert engine.respond("exit").message in responses.EXIT_ATTEMPT_LINES
    assert not engine.state.in_fake_shell
    assert "really exit" in engine.respond("exit").message


@pytest.mark.parametrize("text", ["i want to leave", "let me leave", "how do i quit"])
def test_plain_requests_to_leave_the_shell_get_real_help(text: str) -> None:
    assert "really exit" in _after("exit").respond(text).message


@pytest.mark.parametrize("text", ["`really exit`", "really exit.", "Really exit!"])
@pytest.mark.parametrize("setup", [(), ("exit",), ("my dad died",)])
def test_real_exit_tolerates_copied_punctuation(text: str, setup: tuple[str, ...]) -> None:
    assert _after(*setup).respond(text).should_exit


SUB = ("Unfinished Projects",)


@pytest.mark.parametrize(
    ("start", "command", "end"),
    [
        (SUB, "cd .", SUB),
        (SUB, "cd ..", ()),
        (SUB, "cd..", ()),
        (SUB, "cd ~", ()),
        (SUB, "cd \\", ()),
        (SUB, 'cd "..\\Bad Decisions"', ("Bad Decisions",)),
        ((), "cd ..", ()),
        ((), 'cd ".\\Unfinished Projects\\"', SUB),
        ((), 'cd "C:\\Users\\Player\\unfinished projects"', SUB),
        ((), "cd C:\\Windows", ()),
        ((), "cd README.txt", ()),
    ],
)
def test_shell_navigation(start: tuple[str, ...], command: str, end: tuple[str, ...]) -> None:
    assert fake_shell.execute(command, start, set())[1] == end


def test_shell_paths_work_for_dir_type_and_rm() -> None:
    def run(command: str, cwd: tuple[str, ...] = ()) -> str:
        return fake_shell.execute(command, cwd, {"toaster"})[0]

    assert "todo_2019.txt" in run('dir "Unfinished Projects"')
    assert run('dir "Bad Decisions"') == fake_shell.FAKE_SHELL_BAD_DECISIONS_DIR
    assert "README.txt" in run("dir ..", SUB)
    assert "README.txt" in run("ls -la")
    assert run("dir nowhere") == fake_shell.FAKE_SHELL_DIR_NOT_FOUND
    assert "Nap" in run('type "Unfinished Projects\\todo_2019.txt"')
    assert run("type ..\\toaster_incident.txt", SUB) == "I have documented the incident."
    assert run("rm .\\toaster_incident.txt") == fake_shell.FAKE_SHELL_RM_EVIDENCE


class _InterruptOn(io.StringIO):
    """Raise Ctrl+C the first time `trigger` is printed."""

    def __init__(self, trigger: str) -> None:
        super().__init__()
        self._trigger: str | None = trigger

    def write(self, text: str) -> int:
        if self._trigger and self._trigger in text:
            self._trigger = None
            raise KeyboardInterrupt
        return super().write(text)


@pytest.mark.parametrize(
    ("trigger", "typed", "goodbye"),
    [
        ("ABUSE", "", responses.INTERRUPT_EXIT_LINE),
        (fake_shell.FAKE_SHELL_FAREWELL, "exit\n", responses.INTERRUPT_EXIT_LINE),
        ("Dropping the act", "my dad died\n", responses.SUPPORT_EXIT_MESSAGE),
    ],
)
def test_ctrl_c_while_printing_exits_cleanly(trigger: str, typed: str, goodbye: str) -> None:
    out = _InterruptOn(trigger)
    code = run_cli(engine=_after(), input_stream=io.StringIO(typed), output_stream=out)
    assert code == 0
    assert goodbye.strip() in out.getvalue()


@pytest.mark.parametrize(
    "name",
    [
        "005-v0.5.1-nostalgia-playthrough.md",
        "005-v0.5.1-respect-playthrough.md",
        "007-v0.7.1-cooperative-playthrough.md",
        "007-v0.7.1-combative-playthrough.md",
    ],
)
def test_published_playthroughs_reproduce(name: str) -> None:
    doc = (SPECS / name).read_text(encoding="utf-8")
    seed_match = re.search(r"random\.Random\((\d+)\)", doc)
    assert seed_match
    body = doc.split("```text\n")[1].split("```")[0].strip()
    engine = Engine(random.Random(int(seed_match[1])))
    actual = [engine.opening().message]
    exchanges = 0
    for prompt, line in re.findall(r"^(> |PS C:\\[^>]*> )(.*)$", body, re.MULTILINE):
        assert engine.prompt == prompt
        result = engine.respond(line)
        if result.category.startswith("intent_") or result.category in {"shell_discovery", "fallback"}:
            exchanges += 1
        actual.append(f"{prompt}{line}\n{result.message}".rstrip())
    if name.startswith("007-"):
        assert exchanges == 20
        assert engine.state.turn_count == (24 if "combative" in name else 20)
    assert "\n\n".join(actual) == body
