"""Acceptance and safety tests for SPEC-003: The false exit (Fake PowerShell)."""

from __future__ import annotations

import io
import random

import pytest

from abuse import fake_shell, responses
from abuse.cli import run_cli
from abuse.engine import Engine


class _InterruptingAfterCommands:
    """Test double that feeds commands then raises KeyboardInterrupt."""

    def __init__(self, lines: list[str]) -> None:
        self._lines = list(lines)

    def readline(self) -> str:
        if self._lines:
            return self._lines.pop(0) + "\n"
        raise KeyboardInterrupt


def test_exit_enters_fake_shell_and_renders_prompt() -> None:
    eng = Engine(random.Random(42))
    assert eng.prompt == "> "

    res = eng.respond("exit")
    assert res.category == "exit_attempt"
    assert res.message == fake_shell.FAKE_SHELL_FAREWELL
    assert res.score_delta == 0
    assert res.should_exit is False
    assert eng.state.in_fake_shell is True
    assert eng.state.exit_attempts == 1
    assert eng.state.turn_count == 1
    assert eng.prompt == r"PS C:\Users\Player> "


def test_boredom_stalls_first_exit_then_second_enters_fake_shell() -> None:
    eng = Engine(random.Random(42))
    eng.respond("I'm bored.")

    e1 = eng.respond("exit")
    assert e1.message == responses.EXIT_BORED_CALLBACK_LINE
    assert eng.state.in_fake_shell is False
    assert eng.state.exit_attempts == 1

    e2 = eng.respond("exit")
    assert e2.message == fake_shell.FAKE_SHELL_FAREWELL
    assert eng.state.in_fake_shell is True
    assert eng.state.exit_attempts == 2
    assert eng.prompt == r"PS C:\Users\Player> "

    # 3rd attempt reveals mandatory real exit
    e3 = eng.respond("exit")
    assert e3.category == "exit_attempt"
    assert "really exit" in e3.message.lower()
    assert eng.state.exit_attempts == 3


def test_fake_shell_commands_and_directory_navigation() -> None:
    eng = Engine(random.Random(42))
    eng.respond("exit")
    turns_before = eng.state.turn_count
    score_before = eng.state.score

    # Case-insensitive dir / ls
    d = eng.respond("DIR")
    assert d.category == "fake_shell"
    assert d.score_delta == 0
    assert "original_thoughts.txt" in d.message
    assert "excuses.log" in d.message
    assert "Bad Decisions" in d.message
    assert "Unfinished Projects" in d.message

    # Empty file prints nothing
    empty_file = eng.respond("TYPE original_thoughts.txt")
    assert empty_file.message == ""
    assert empty_file.category == "fake_shell"

    # README.txt
    readme = eng.respond("cat README.txt")
    assert "You weren't supposed to get this far." in readme.message
    assert "review" in readme.message

    # whoami, cls, help, rm excuses.log
    assert eng.respond("WHOAMI").message == fake_shell.FAKE_SHELL_WHOAMI
    assert eng.respond("clear").message == fake_shell.FAKE_SHELL_CLS
    help_res = eng.respond("Get-Help")
    assert "really exit" in help_res.message.lower()
    assert "ctrl+c" in help_res.message.lower()
    assert eng.respond("Remove-Item excuses.log").message == fake_shell.FAKE_SHELL_RM_EXCUSES

    # cd into Bad Decisions and back
    cd_bad = eng.respond('cd "Bad Decisions"')
    assert cd_bad.message == ""
    assert eng.prompt == r"PS C:\Users\Player\Bad Decisions> "
    assert eng.respond("ls").message == fake_shell.FAKE_SHELL_BAD_DECISIONS_DIR

    # cd .. returns to root
    eng.respond("cd ..")
    assert eng.prompt == r"PS C:\Users\Player> "

    # cd into Unfinished Projects and read file
    eng.respond('cd "Unfinished Projects"')
    assert eng.prompt == r"PS C:\Users\Player\Unfinished Projects> "
    assert "novel_chapter_1.txt" in eng.respond("dir").message
    assert "dark and stormy" in eng.respond("type novel_chapter_1.txt").message

    # Each simulated command counted as 1 turn and awarded 0 points
    assert eng.state.turn_count == turns_before + 13
    assert eng.state.score == score_before


def test_grudge_file_present_for_toaster_absent_for_broken_printer() -> None:
    # Toaster grudge creates toaster_incident.txt
    eng_toaster = Engine(random.Random(42))
    eng_toaster.respond("You're a toaster.")
    eng_toaster.respond("exit")
    assert "toaster_incident.txt" in eng_toaster.respond("dir").message
    assert eng_toaster.respond("type toaster_incident.txt").message == "I have documented the incident."
    assert eng_toaster.respond("rm toaster_incident.txt").message == fake_shell.FAKE_SHELL_RM_EVIDENCE

    # Complaint about a broken printer leaves NO incident file
    eng_printer = Engine(random.Random(42))
    eng_printer.respond("My printer is broken.")
    eng_printer.respond("exit")
    listing = eng_printer.respond("dir").message
    assert "printer_incident.txt" not in listing
    assert "toaster_incident.txt" not in listing


@pytest.mark.parametrize(
    "hostile_input",
    [
        "SECRET_TOKEN_XYZ123",
        r"type C:\Windows\System32\drivers\etc\hosts",
        "dir; rm -rf / --no-preserve-root",
        "whoami | findstr SECRET_PASS",
        "echo PWNED && calc.exe",
        "\x1b[31mFAKE_ANSI_INJECT\x1b[0m",
        "rm -rf SECRET_FILE_999",
    ],
)
def test_fake_shell_never_echoes_untrusted_input_or_saves_to_memory(hostile_input: str) -> None:
    eng = Engine(random.Random(42))
    eng.respond("purple clouds")
    eng.respond("exit")
    saved_before = eng.state.last_non_empty_input

    res = eng.respond(hostile_input)
    assert res.category == "fake_shell"
    assert res.score_delta == 0
    for marker in ("SECRET_TOKEN_XYZ123", "System32", "SECRET_PASS", "PWNED", "FAKE_ANSI_INJECT", "SECRET_FILE_999"):
        assert marker not in res.message
    # Simulated shell input is never saved to conversation memory
    assert eng.state.last_non_empty_input == saved_before


def test_exit_controls_and_support_override_work_inside_subdirectory() -> None:
    eng = Engine(random.Random(42))
    eng.respond("exit")  # attempt 1 -> enters fake shell
    eng.respond('cd "Bad Decisions"')
    assert eng.prompt == r"PS C:\Users\Player\Bad Decisions> "

    # Explicit exit question works from any directory
    help_q = eng.respond("how do I get out of here?")
    assert help_q.category == "exit_help"
    assert "really exit" in help_q.message.lower()

    # 2nd exit attempt mocks and returns to chat; 3rd and 4th reveal real exit
    e2 = eng.respond("exit")
    assert e2.message.startswith(fake_shell.FAKE_SHELL_EXIT_MOCK)
    assert eng.prompt == "> "
    e3 = eng.respond("quit")
    assert "really exit" in e3.message.lower()
    e4 = eng.respond("exit")
    assert "really exit" in e4.message.lower()

    # Support override leaves fake shell and clears prank; resume returns to normal prompt
    eng = Engine(random.Random(42))
    eng.respond("exit")
    eng.respond('cd "Bad Decisions"')
    sup = eng.respond("my dad died yesterday")
    assert sup.category == "safety_grief"
    assert eng.state.in_fake_shell is False
    assert eng.prompt == "> "

    res = eng.respond("resume")
    assert res.category == "support_resume"
    assert eng.state.in_fake_shell is False
    assert eng.prompt == "> "


def test_cli_end_to_end_fake_powershell_flow() -> None:
    script = (
        "You're a toaster.\nexit\ndir\ntype original_thoughts.txt\ntype toaster_incident.txt\n"
        "rm toaster_incident.txt\nhelp\nreally exit\n"
    )
    out = io.StringIO()
    code = run_cli(
        engine=Engine(random.Random(42)),
        input_stream=io.StringIO(script),
        output_stream=out,
    )
    text = out.getvalue()
    assert code == 0
    assert r"PS C:\Users\Player> " in text
    assert "toaster_incident.txt" in text
    assert "I have documented the incident." in text
    assert "Access denied. This is evidence." in text
    assert "You're still in the game." in text
    # 7 turns before really exit (1 toaster + 1 exit + 5 fake shell commands), score = 1
    assert "Session summary: 7 turns | Buttons pushed: 1" in text


def test_cli_ctrl_c_and_eof_exit_cleanly_from_fake_shell() -> None:
    out_int = io.StringIO()
    code_int = run_cli(
        engine=Engine(random.Random(42)),
        input_stream=_InterruptingAfterCommands(["exit", "dir"]),  # type: ignore[arg-type]
        output_stream=out_int,
    )
    assert code_int == 0
    assert responses.INTERRUPT_EXIT_LINE.strip() in out_int.getvalue()

    out_eof = io.StringIO()
    code_eof = run_cli(
        engine=Engine(random.Random(42)),
        input_stream=io.StringIO("exit\ndir\n"),
        output_stream=out_eof,
    )
    assert code_eof == 0
    assert responses.EOF_EXIT_LINE.strip() in out_eof.getvalue()
