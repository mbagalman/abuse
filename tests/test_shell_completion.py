"""Completion only edits the line. The ordinary shell parser acts on Enter."""

from __future__ import annotations

import io
import random
from copy import deepcopy

import pytest

from abuse import fake_shell, shell_input
from abuse.cli import run_cli
from abuse.engine import MAX_INPUT_LENGTH, Engine
from abuse.shell_input import CompletionCycle


def shell(*setup: str) -> Engine:
    game = Engine(random.Random(12))
    game.opening()
    for line in setup:
        game.respond(line)
    game.respond("exit")
    assert game.state.in_fake_shell
    return game


@pytest.mark.parametrize(
    ("typed", "completed"),
    [
        ("cd B", 'cd "Bad Decisions"'),
        ("CD baD ", 'CD "Bad Decisions"'),
        ("sl 'b", "sl 'Bad Decisions'"),
        ('Set-Location "B', 'Set-Location "Bad Decisions"'),
        (r"cd .\b", r'cd ".\Bad Decisions"'),
        (r"cd ~\b", r'cd "~\Bad Decisions"'),
        ("  cd   /B", '  cd   "/Bad Decisions"'),
        (r"cd c:\users\player\b", r'cd "c:\users\player\Bad Decisions"'),
    ],
)
def test_tab_quotes_space_and_preserves_style(typed, completed):
    game = shell()
    assert game.shell_completions(typed) == (completed,)
    assert game.state.fake_shell_cwd == ()
    assert game.respond(completed).message == ""
    assert game.state.fake_shell_cwd == ("Bad Decisions",)
    assert game.respond("dir").message == fake_shell.FAKE_SHELL_BAD_DECISIONS_DIR


def test_complete_child_after_quoted_folder_and_parent_relative_paths():
    game = shell()
    (directory,) = game.shell_completions("cat U")
    (file,) = game.shell_completions(directory + r"\n")
    assert file == r'cat "Unfinished Projects\novel_chapter_1.txt"'
    assert game.respond(file).message == "It was a dark and stormy"
    assert game.respond(directory + r"\todo_2019.txt").message.endswith("Nap.")
    game.respond('cd "Unfinished Projects"')
    assert game.shell_completions("cd ") == ()
    assert game.shell_completions("gc ") == (
        "gc novel_chapter_1.txt",
        "gc todo_2019.txt",
    )
    assert game.shell_completions("gc read") == ()
    assert game.shell_completions(r"gc ..\rea") == (r"gc ..\README.txt",)
    assert game.shell_completions("dir ../b") == ('dir "../Bad Decisions"',)
    assert game.shell_completions(r"cd C:\Us") == (r"cd C:\Users\Player",)
    assert game.shell_completions("type ~/re") == ("type ~/README.txt",)


@pytest.mark.parametrize(
    "verb", ["dir", "ls", "gci", "Get-ChildItem", "cd", "sl", "Set-Location"]
)
def test_only_directories_for_navigation_and_listing(verb):
    game = shell()
    assert game.shell_completions(verb + " ") == (
        verb + ' "Bad Decisions"',
        verb + ' "Unfinished Projects"',
    )
    assert game.shell_completions(verb + " read") == ()


@pytest.mark.parametrize(
    "verb", ["cat", "gc", "type", "Get-Content", "rm", "del", "ri", "Remove-Item"]
)
def test_read_and_remove_aliases_complete_only_visible_files(verb):
    game = shell("toaster")
    assert game.shell_completions(verb + " To") == (verb + " toaster_incident.txt",)
    assert game.shell_completions(verb + " re") == (verb + " README.txt",)
    assert game.shell_completions(verb + " calc") == ()


def test_ledger_and_mood_files_are_gated_and_tab_does_not_read_them():
    game = shell()
    assert game.shell_completions("type do_") == ()
    assert game.shell_completions("type perf") == ()
    game = shell("you're funny", "I mean it")
    before = deepcopy(game.state)
    rng = game._rng.getstate()
    assert game.shell_completions("type perf") == ("type performance_review.txt",)
    assert game.shell_completions("type do_") == ("type do_not_open.txt",)
    assert game.state == before
    assert game._rng.getstate() == rng
    assert not game.state.memory.read_events
    game.respond("type do_not_open.txt")
    assert game.state.memory.read_events == {"confession"}
    game.respond("same")
    assert not game.state.in_fake_shell
    assert game.shell_completions("cd B") == ()


def test_command_and_path_cycles_wrap_reverse_and_restart_after_edit():
    game = shell()
    assert game.shell_completions("get-") == (
        "Get-ChildItem",
        "Get-Content",
        "Get-Help",
        "Get-Location",
    )
    assert game.shell_completions("who") == ("whoami",)
    assert game.shell_completions("really e") == ("really exit",)
    assert game.shell_completions("Get-C") == ("Get-ChildItem", "Get-Content")
    cycle = CompletionCycle(game.shell_completions)
    first = cycle.step("get-c")
    assert first == "Get-ChildItem"
    assert cycle.step(first) == "Get-Content"
    assert cycle.step("Get-Content") == first
    assert cycle.step("cd ", reverse=True) == 'cd "Unfinished Projects"'
    assert cycle.step('cd "Unfinished Projects"', reverse=True) == 'cd "Bad Decisions"'
    assert cycle.step("cd Nope") == "cd Nope"
    assert cycle.step("cd b") == 'cd "Bad Decisions"'


@pytest.mark.parametrize(
    "text",
    [
        "cd README",
        r"cd C:\Windows",
        r"cat C:\Users\SomebodyElse\sec",
        "git che",
        "type missing/file",
        "cd B|dir",
        "cat \x1b[2J",
        "rm $env:PATH",
        "type " + "x" * MAX_INPUT_LENGTH,
        "type ../.git/",
        "dir ../src/",
        "pwd B",
    ],
)
def test_no_host_completions_or_echo_on_miss(text):
    assert shell().shell_completions(text) == ()


def test_cli_only_dispatches_interactive_reader_inside_the_shell(monkeypatch):
    game = Engine(random.Random(3))
    prompts = []

    def read(inp, out, complete):
        prompts.append(game.prompt)
        if len(prompts) == 1:
            return complete("cd b")[0] + "\r\n"
        return complete("bac")[0] + "\r\n"

    monkeypatch.setattr(shell_input, "readline", read)
    out = io.StringIO()
    run_cli(game, io.StringIO("exit\nreally exit\n"), out)
    assert prompts == [r"PS C:\Users\Player> ", r"PS C:\Users\Player\Bad Decisions> "]
    assert game.state.turn_count == 3
    assert game.state.score == 0


def test_redirected_lines_do_not_treat_pasted_tabs_as_keyboard_input():
    source = io.StringIO("cd B\t\n")
    assert (
        shell_input.readline(
            source, io.StringIO(), lambda _: pytest.fail("unexpected completion")
        )
        == "cd B\t\n"
    )


@pytest.mark.parametrize(
    ("origin", "cursor", "typed", "expected"),
    [
        (0, 8, 3, 5),
        (22, 32, 4, 6),
        (0, 4, 4, 0),
        (0, 20, 4, 0),
        (0, 3, 4, 0),
    ],
)
def test_echoed_tab_is_one_stop_wide(origin, cursor, typed, expected):
    assert shell_input.echoed_tab_columns(origin, cursor, typed) == expected


def test_retract_tab_erases_only_the_echoed_stop():
    reader = object.__new__(shell_input._WindowsConsole)
    reader.stdout = 1
    reader.info = shell_input._ScreenInfo()
    reader.info.size.X = 80
    reader.info.cursor.X = 8
    reader.info.cursor.Y = 0

    class Kernel:
        def GetConsoleScreenBufferInfo(self, handle, info):
            return True

    class Sink:
        def __init__(self):
            self.written: list[str] = []

        def write(self, text):
            self.written.append(text)

        def flush(self):
            return None

    reader.kernel = Kernel()
    sink = Sink()
    reader.out = sink
    moved: list[int] = []
    reader._back = lambda count: moved.append(count)
    reader._retract_tab((0, 0, 80), 3)
    assert sink.written == [" " * 5]
    assert moved == [5, 5]
    reader.info.size.X = 100
    reader._retract_tab((0, 0, 80), 3)
    assert sink.written == [" " * 5]


def test_redraw_error_keeps_the_line_already_read():
    events = iter(["cd \t", 'cd "Bad Decisions"\r\n'])

    class Console:
        def ReadConsoleW(self, handle, buffer, size, count, control):
            typed = next(events)
            buffer.value = typed
            count._obj.value = len(typed)
            control._obj.key_state = 0
            return True

    reader = object.__new__(shell_input._WindowsConsole)
    reader.stdin = 1
    reader.kernel = Console()
    reader._capture_mark = lambda: (0, 0, 80)
    reader._retract_tab = lambda mark, length: None

    def fail(old, new):
        raise OSError("cursor")

    reader.replace = fail
    line = reader.read(CompletionCycle(shell().shell_completions))
    assert line == 'cd "Bad Decisions"\r\n'


def test_failed_console_read_is_not_taken_again(monkeypatch):
    class Boom:
        def __init__(self, inp, out):
            return None

        def can_complete(self):
            return True

        def read(self, cycle):
            raise OSError("lost the cursor")

    stream = io.StringIO("again\n")
    stream.isatty = lambda: True
    monkeypatch.setattr(shell_input.sys, "platform", "win32")
    monkeypatch.setattr(shell_input.sys, "stdin", stream)
    monkeypatch.setattr(shell_input.sys, "stdout", stream)
    monkeypatch.setattr(shell_input, "_WindowsConsole", Boom)
    with pytest.raises(OSError, match="lost the cursor"):
        shell_input.readline(stream, stream, lambda line: ())
    assert stream.readline() == "again\n"


def test_console_setup_failure_reads_the_stream_once(monkeypatch):
    class Broken:
        def __init__(self, inp, out):
            raise OSError("no console")

    stream = io.StringIO("dir\n")
    stream.isatty = lambda: True
    monkeypatch.setattr(shell_input.sys, "platform", "win32")
    monkeypatch.setattr(shell_input.sys, "stdin", stream)
    monkeypatch.setattr(shell_input.sys, "stdout", stream)
    monkeypatch.setattr(shell_input, "_WindowsConsole", Broken)
    assert shell_input.readline(stream, stream, lambda line: ()) == "dir\n"


def test_native_console_resumes_editing_after_each_tab(monkeypatch):
    # Exercise the ReadConsoleW protocol without needing a physical keyboard.
    game = shell()
    edits = []
    events = iter(
        [
            ("", "cd \t", 0),
            ('cd "Bad Decisions"', 'cd "Bad Decisions"\t', 0x10),
            ('cd "Unfinished Projects"', 'cd "Unfinished Projects"\r\n', 0),
        ]
    )

    class Console:
        def ReadConsoleW(self, handle, buffer, size, count, control):
            initial, typed, keys = next(events)
            assert control._obj.wake_mask == 1 << ord("\t")
            assert buffer[: control._obj.initial] == initial
            buffer.value = typed
            count._obj.value = len(typed)
            control._obj.key_state = keys
            return True

    reader = object.__new__(shell_input._WindowsConsole)
    reader.stdin = 1
    reader.kernel = Console()
    reader._capture_mark = lambda: (0, 0, 80)
    order = []
    reader._retract_tab = lambda mark, length: order.append(("tab", length))
    monkeypatch.setattr(
        reader,
        "replace",
        lambda old, new: order.append(("edit", len(old))) or edits.append((old, new)),
    )
    line = reader.read(CompletionCycle(game.shell_completions))
    assert line == 'cd "Unfinished Projects"\r\n'
    assert order == [("tab", 3), ("edit", 3), ("tab", 18), ("edit", 18)]
    assert len(edits) == 2
    assert game.state.turn_count == 1
    assert game.state.fake_shell_cwd == ()
