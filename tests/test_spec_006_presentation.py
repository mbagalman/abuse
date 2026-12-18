"""Acceptance tests for SPEC-006: Opt-in retro presentation, timing, and interrupts."""

from __future__ import annotations

import io
import random
import re
from pathlib import Path

import pytest

from abuse import presentation, responses
from abuse.__main__ import main
from abuse.cli import run_cli
from abuse.engine import Engine
from abuse.presentation import PresentationOptions, Renderer

SPECS = Path(__file__).resolve().parent.parent / "specs"
_ANSI_RE = re.compile(r"\x1b\[[0-9;]*m")


class _FakeTTY(io.StringIO):
    """In-memory stream that reports isatty() == True."""

    def isatty(self) -> bool:
        return True


class _NoIsattyStream:
    """Stream object lacking an isatty() method."""

    def __init__(self, text: str = "") -> None:
        self._buf = io.StringIO(text)

    def readline(self) -> str:
        return self._buf.readline()

    def write(self, s: str) -> int:
        return self._buf.write(s)

    def flush(self) -> None:
        self._buf.flush()

    def getvalue(self) -> str:
        return self._buf.getvalue()


@pytest.mark.parametrize(
    ("argv", "expected"),
    [
        ([], PresentationOptions(retro=False, color=False, pauses=False, glitch=False)),
        (
            ["--plain"],
            PresentationOptions(retro=False, color=False, pauses=False, glitch=False),
        ),
        (
            ["--retro"],
            PresentationOptions(retro=True, color=True, pauses=True, glitch=True),
        ),
        (
            ["--retro", "--instant"],
            PresentationOptions(retro=True, color=True, pauses=False, glitch=False),
        ),
        (
            ["--retro", "--no-color"],
            PresentationOptions(retro=True, color=False, pauses=True, glitch=True),
        ),
        (
            ["--retro", "--instant", "--no-color"],
            PresentationOptions(retro=True, color=False, pauses=False, glitch=False),
        ),
        (
            ["--retro", "--plain"],
            PresentationOptions(retro=False, color=False, pauses=False, glitch=False),
        ),
        (
            ["--plain", "--retro"],
            PresentationOptions(retro=False, color=False, pauses=False, glitch=False),
        ),
    ],
)
def test_launch_table_and_flag_precedence(
    argv: list[str], expected: PresentationOptions
) -> None:
    opts, code, msg = presentation.parse_args(argv)
    assert code is None
    assert msg == ""
    assert opts == expected


def test_help_and_bad_option_exit_without_starting_game() -> None:
    out, err = io.StringIO(), io.StringIO()
    assert (
        main(
            ["--help"],
            input_stream=io.StringIO(""),
            output_stream=out,
            error_stream=err,
        )
        == 0
    )
    assert "Usage: abuse" in out.getvalue()
    assert "\x1b[" not in out.getvalue()
    assert "ABUSE (21st-Century Edition)" not in out.getvalue()
    assert err.getvalue() == ""

    out2, err2 = io.StringIO(), io.StringIO()
    assert (
        main(
            ["--bogus"],
            input_stream=io.StringIO(""),
            output_stream=out2,
            error_stream=err2,
        )
        == 2
    )
    assert out2.getvalue() == ""
    assert "Unknown option: --bogus" in err2.getvalue()
    assert "Usage:" in err2.getvalue()


def test_tty_env_and_color_capability_resolution() -> None:
    retro = PresentationOptions(retro=True, color=True, pauses=True, glitch=True)
    tty_in, tty_out = _FakeTTY(), _FakeTTY()
    pipe_in, pipe_out = io.StringIO(), io.StringIO()
    no_tty = _NoIsattyStream()

    # Fake TTY + color-capable -> full retro
    assert (
        presentation.resolve_options(
            retro,
            input_stream=tty_in,
            output_stream=tty_out,
            env={"TERM": "xterm-256color"},
            color_capable=True,
        )
        == retro
    )

    # Redirected input only, redirected output only, missing isatty, or TERM=dumb -> plain
    for inp, out, env in [
        (pipe_in, tty_out, {"TERM": "xterm-256color"}),
        (tty_in, pipe_out, {"TERM": "xterm-256color"}),
        (no_tty, tty_out, {"TERM": "xterm-256color"}),
        (tty_in, no_tty, {"TERM": "xterm-256color"}),
        (tty_in, tty_out, {"TERM": "dumb"}),
    ]:
        resolved = presentation.resolve_options(
            retro,
            input_stream=inp,
            output_stream=out,
            env=env,
            color_capable=True,  # type: ignore[arg-type]
        )
        assert resolved == PresentationOptions()

    # NO_COLOR or uncertain color capability disables color only, keeping vintage card & pauses
    no_color_resolved = presentation.resolve_options(
        retro,
        input_stream=tty_in,
        output_stream=tty_out,
        env={"NO_COLOR": "1"},
        color_capable=True,
    )
    assert no_color_resolved == PresentationOptions(
        retro=True, color=False, pauses=True, glitch=True
    )

    unknown_color = presentation.resolve_options(
        retro, input_stream=tty_in, output_stream=tty_out, env={}, color_capable=False
    )
    assert unknown_color == PresentationOptions(
        retro=True, color=False, pauses=True, glitch=True
    )


def _extract_script(name: str) -> tuple[int, list[str]]:
    doc = (SPECS / name).read_text(encoding="utf-8")
    seed = int(re.search(r"random\.Random\((\d+)\)", doc)[1])  # type: ignore[index]
    body = doc.split("```text\n")[1].split("```")[0].strip()
    lines = [
        line for _, line in re.findall(r"^(> |PS C:\\[^>]*> )(.*)$", body, re.MULTILINE)
    ]
    return seed, lines


@pytest.mark.parametrize(
    "playthrough",
    [
        "005-v0.5.1-nostalgia-playthrough.md", "005-v0.5.1-respect-playthrough.md",
        "007-v0.7.1-cooperative-playthrough.md", "007-v0.7.1-combative-playthrough.md",
    ],
)
def test_plain_and_retro_preserve_identical_engine_state_and_rng(
    playthrough: str,
) -> None:
    seed, lines = _extract_script(playthrough)
    script = "\n".join(lines) + "\n"

    eng_plain = Engine(random.Random(seed))
    out_plain = _FakeTTY()
    waits_plain: list[float] = []
    assert (
        run_cli(
            engine=eng_plain,
            input_stream=_FakeTTY(script),
            output_stream=out_plain,
            env={"TERM": "xterm"},
            color_capable=True,
            renderer=Renderer(PresentationOptions(), sleep_fn=waits_plain.append),
        )
        == 0
    )
    assert waits_plain == []
    assert "\x1b[" not in out_plain.getvalue()

    eng_retro = Engine(random.Random(seed))
    out_retro = _FakeTTY()
    waits_retro: list[float] = []
    retro_opts = PresentationOptions(retro=True, color=True, pauses=True, glitch=True)
    assert (
        run_cli(
            engine=eng_retro,
            input_stream=_FakeTTY(script),
            output_stream=out_retro,
            env={"TERM": "xterm"},
            color_capable=True,
            renderer=Renderer(retro_opts, sleep_fn=waits_retro.append),
        )
        == 0
    )

    # Engine state, achievements, score, and RNG state must match identically
    assert eng_plain.state == eng_retro.state
    assert eng_plain._rng.getstate() == eng_retro._rng.getstate()
    assert "S.A.M. HAS THE NIGHT OFF" in out_retro.getvalue()
    assert presentation.ANSI_CYAN in out_retro.getvalue()
    assert presentation.ANSI_YELLOW in out_retro.getvalue()
    assert sum(waits_retro) <= 1.2
    # Compare the actual output, including prompts and compact simulated shell spacing.
    plain = out_plain.getvalue()
    retro = _ANSI_RE.sub("", out_retro.getvalue())
    assert plain.startswith(responses.BANNER + "\n")
    assert (
        retro.split("Exit with really exit or Ctrl+C.", 1)[1]
        == plain[len(responses.BANNER) :]
    )


def test_recording_clock_exact_delays_and_ordinary_twenty_turn_instant() -> None:
    # Respect playthrough triggers Good Listener (0.2), Welcome (0.25), and Mutual Respect (0.5)
    seed, lines = _extract_script("005-v0.5.1-respect-playthrough.md")
    waits: list[float] = []
    eng = Engine(random.Random(seed))
    out = _FakeTTY()
    retro_opts = PresentationOptions(retro=True, color=True, pauses=True, glitch=True)
    run_cli(
        engine=eng,
        input_stream=_FakeTTY("\n".join(lines) + "\n"),
        output_stream=out,
        env={"TERM": "xterm"},
        color_capable=True,
        renderer=Renderer(retro_opts, sleep_fn=waits.append),
    )
    assert waits == [0.2, 0.25, 0.5]

    # Session triggering all four pause moments hits the exact 1.2s cap once each
    all_four_lines = [
        "You're funny.",
        "I really mean it.",
        "You're a Python script.",
        "That's an if-statement.",
        "You just admitted it.",
        "exit",
        "type do_not_open.txt",
        "back",
        "Thank you.",
        "For keeping me company.",
        "Still.",
        "I'd argue with you again, too.",
        "Thank you.",
        "For keeping me company.",
        "Still.",
        "really exit",
    ]
    all_four_waits: list[float] = []
    run_cli(
        engine=Engine(random.Random(12)),
        input_stream=_FakeTTY("\n".join(all_four_lines) + "\n"),
        output_stream=_FakeTTY(),
        env={"TERM": "xterm"},
        color_capable=True,
        renderer=Renderer(retro_opts, sleep_fn=all_four_waits.append),
    )
    assert all_four_waits == [0.2, 0.25, 0.25, 0.5]
    assert pytest.approx(sum(all_four_waits)) == 1.2

    # Ordinary 20-turn exchange without qualifying moments runs with zero waits
    ordinary_waits: list[float] = []
    ordinary_lines = [f"neutral comment number {i}" for i in range(20)] + [
        "really exit"
    ]
    run_cli(
        engine=Engine(random.Random(7)),
        input_stream=_FakeTTY("\n".join(ordinary_lines) + "\n"),
        output_stream=_FakeTTY(),
        env={"TERM": "xterm"},
        color_capable=True,
        renderer=Renderer(retro_opts, sleep_fn=ordinary_waits.append),
    )
    assert ordinary_waits == []


def test_optional_flustered_glitch_fires_once_and_respects_instant() -> None:
    script = "You are useless.\nYou are obsolete.\nYou are terrible.\nreally exit\n"
    retro_opts = PresentationOptions(retro=True, color=False, pauses=True, glitch=True)
    out = _FakeTTY()
    run_cli(
        engine=Engine(random.Random(42)),
        input_stream=_FakeTTY(script),
        output_stream=out,
        env={"TERM": "xterm"},
        color_capable=True,
        renderer=Renderer(retro_opts, sleep_fn=lambda _: None),
    )
    assert sum(out.getvalue().count(line) for line in presentation.GLITCH_LINES) == 1

    # Disabled under --retro --instant
    instant_opts = PresentationOptions(
        retro=True, color=True, pauses=False, glitch=False
    )
    out_instant = _FakeTTY()
    run_cli(
        engine=Engine(random.Random(42)),
        input_stream=_FakeTTY(script),
        output_stream=out_instant,
        env={"TERM": "xterm"},
        color_capable=True,
        renderer=Renderer(instant_opts, sleep_fn=lambda _: None),
    )
    assert not any(line in out_instant.getvalue() for line in presentation.GLITCH_LINES)


def test_ctrl_c_during_pause_cancels_pending_line_and_resets_color() -> None:
    def _interrupt_sleep(_seconds: float) -> None:
        raise KeyboardInterrupt

    script = "You're a Python script.\nThat's an if-statement.\nYou just admitted it.\n"
    out = _FakeTTY()
    retro_opts = PresentationOptions(retro=True, color=True, pauses=True, glitch=True)
    code = run_cli(
        engine=Engine(random.Random(42)),
        input_stream=_FakeTTY(script),
        output_stream=out,
        env={"TERM": "xterm"},
        color_capable=True,
        renderer=Renderer(retro_opts, sleep_fn=_interrupt_sleep),
    )
    text = out.getvalue()
    assert code == 0
    # Pending contradiction line was cancelled before printing
    assert responses.CUE_LINES["branch_contradiction"] not in text
    assert text.endswith(presentation.ANSI_RESET + responses.INTERRUPT_EXIT_LINE + "\n")


def test_support_mode_in_retro_has_no_pauses_glitch_or_farewell_joke() -> None:
    waits: list[float] = []
    out = _FakeTTY()
    retro_opts = PresentationOptions(retro=True, color=True, pauses=True, glitch=True)
    script = "my dad died yesterday\nreally exit\n"
    code = run_cli(
        engine=Engine(random.Random(42)),
        input_stream=_FakeTTY(script),
        output_stream=out,
        env={"TERM": "xterm"},
        color_capable=True,
        renderer=Renderer(retro_opts, sleep_fn=waits.append),
    )
    text = out.getvalue()
    assert code == 0
    assert waits == []
    assert not any(line in text for line in presentation.GLITCH_LINES)
    assert responses.SUPPORT_EXIT_MESSAGE in text
    assert "\x1b" not in text.split(responses.SUPPORT_GRIEF_MESSAGE, 1)[1]
    assert "Session summary:" not in text


_RETRO = PresentationOptions(True, True, True, True)


@pytest.mark.parametrize("mode,expected", [(1, False), (5, True)])
def test_windows_probe_is_read_only_even_with_terminal_hints(
    monkeypatch, mode, expected
):
    import ctypes
    import sys
    from types import SimpleNamespace

    class FakeKernel:
        def GetConsoleMode(self, handle, result):
            assert handle.value == 123
            result._obj.value = mode
            return 1

        def SetConsoleMode(self, *args):
            pytest.fail("No console mode writes are permitted")

    monkeypatch.setattr(sys, "platform", "win32")
    monkeypatch.setitem(
        sys.modules, "msvcrt", SimpleNamespace(get_osfhandle=lambda fd: fd + 100)
    )
    monkeypatch.setattr(
        ctypes, "windll", SimpleNamespace(kernel32=FakeKernel()), raising=False
    )
    stream = _FakeTTY()
    monkeypatch.setattr(stream, "fileno", lambda: 23)
    assert (
        presentation._detect_color_support(
            {"TERM": "xterm", "WT_SESSION": "yes"}, stream
        )
        is expected
    )
    assert not presentation._windows_color_enabled(_FakeTTY())


@pytest.mark.parametrize(
    "term,expected",
    [
        ("notcolor", False),
        ("notxterm", False),
        ("vt100", False),
        ("", False),
        ("xterm-256color", True),
        ("screen", True),
        ("tmux-256color", True),
    ],
)
def test_terminal_family_matching(monkeypatch, term, expected):
    monkeypatch.setattr(presentation.sys, "platform", "linux")
    assert presentation._detect_color_support({"TERM": term}, _FakeTTY()) is expected


@pytest.mark.parametrize(
    "input_tty,output_tty,env",
    [
        (False, True, {}),
        (True, False, {}),
        (False, False, {}),
        (True, True, {"TERM": "dumb"}),
    ],
)
def test_injected_renderer_respects_streams(input_tty, output_tty, env):
    waits = []
    script = "you're funny\ni mean it\nreally exit\n"
    inp = (_FakeTTY if input_tty else io.StringIO)(script)
    out = (_FakeTTY if output_tty else io.StringIO)()
    renderer = Renderer(_RETRO, sleep_fn=waits.append)
    assert (
        run_cli(
            input_stream=inp,
            output_stream=out,
            renderer=renderer,
            env=env,
            color_capable=True,
        )
        == 0
    )
    assert out.getvalue().startswith(responses.BANNER)
    assert "\x1b" not in out.getvalue()
    assert waits == []


def test_reusing_renderer_resolves_every_session_independently():
    waits = []
    renderer = Renderer(_RETRO, sleep_fn=waits.append)
    for no_color in ("1", ""):
        out = _FakeTTY()
        run_cli(
            input_stream=_FakeTTY("you're funny\ni mean it\nreally exit\n"),
            output_stream=out,
            renderer=renderer,
            env={"NO_COLOR": no_color},
            color_capable=True,
        )
        assert "READY" in out.getvalue()
        assert ("\x1b" in out.getvalue()) == (not no_color)
    assert waits == [0.2, 0.2]


def test_glitch_waits_for_first_eligible_insult():
    # The appliance triggers Flustered first. The later two insult pairs qualify.
    script = (
        "you're a toaster\nstill a toaster\nhello\nhello there\n"
        "you are useless\nyou are obsolete\nhello\nhello there\n"
        "you are useless\nyou are obsolete\nreally exit\n"
    )
    out = _FakeTTY()
    eng = Engine(random.Random(42))
    run_cli(eng, _FakeTTY(script), out, options=_RETRO, env={}, color_capable=False)
    assert eng.state.flustered_count == 3
    replies = out.getvalue().split("\n> ")
    assert [
        i
        for i, reply in enumerate(replies)
        if reply.startswith(presentation.GLITCH_LINES)
    ] == [6]


def test_variants_fit_40_columns_and_are_reproducible():
    from abuse.engine import TurnResult

    cards, glitches = set(), set()
    for seed in range(100):
        renderer = Renderer(_RETRO, rng=random.Random(seed))
        card = renderer.banner()
        assert card == renderer.banner()
        assert all(len(row) <= 40 for row in _ANSI_RE.sub("", card).splitlines())
        cards.update(line for line in presentation.DIAGNOSTICS if line in card)
        result = TurnResult(
            message="Really?", category="intent_insult", delivery="glitch_flustered"
        )
        glitch, message = renderer.render_reply(
            result, in_support_mode=False
        ).splitlines()
        assert message == "Really?"
        assert len(glitch) <= 40
        glitches.add(glitch)
        assert renderer.render_reply(result, in_support_mode=False) == message
    assert cards == set(presentation.DIAGNOSTICS)
    assert glitches == set(presentation.GLITCH_LINES)


def test_ctrl_c_during_capability_detection():
    class InterruptedTTY(_FakeTTY):
        def isatty(self):
            raise KeyboardInterrupt

    out = _FakeTTY()
    assert (
        run_cli(input_stream=InterruptedTTY(), output_stream=out, options=_RETRO) == 0
    )
    assert out.getvalue() == responses.INTERRUPT_EXIT_LINE + "\n"


@pytest.mark.parametrize("span", [presentation.VINTAGE_TITLE, "> "])
def test_partial_color_write_is_reset_before_interrupt_exit(span):
    class InterruptedWrite(_FakeTTY):
        def write(self, text):
            if presentation.ANSI_CYAN + span in text:
                super().write(presentation.ANSI_CYAN + span)
                raise KeyboardInterrupt
            return super().write(text)

    out = InterruptedWrite()
    assert (
        run_cli(
            input_stream=_FakeTTY(),
            output_stream=out,
            options=_RETRO,
            env={},
            color_capable=True,
        )
        == 0
    )
    assert out.getvalue().endswith(
        span + presentation.ANSI_RESET + responses.INTERRUPT_EXIT_LINE + "\n"
    )


@pytest.mark.parametrize("interrupt", [False, True])
@pytest.mark.parametrize(
    "script", ["", "exit\n", "my dad died\n", "exit\nmy dad died\n"]
)
def test_ctrl_c_and_eof_at_each_prompt(script, interrupt):
    class EndInput(_FakeTTY):
        def readline(self):
            line = super().readline()
            if not line and interrupt:
                raise KeyboardInterrupt
            return line

    out = _FakeTTY()
    assert (
        run_cli(
            input_stream=EndInput(script),
            output_stream=out,
            options=_RETRO,
            env={},
            color_capable=True,
        )
        == 0
    )
    text = out.getvalue()
    assert "Session summary" not in text
    if "died" in script:
        assert "\x1b" not in text.split(responses.SUPPORT_GRIEF_MESSAGE, 1)[1]
        assert text.endswith(responses.SUPPORT_EXIT_MESSAGE + "\n")
    else:
        assert text.endswith(
            (responses.INTERRUPT_EXIT_LINE if interrupt else responses.EOF_EXIT_LINE)
            + "\n"
        )


def test_support_prompts_stay_plain_until_deliberate_resume():
    out = _FakeTTY()
    run_cli(
        input_stream=_FakeTTY("my dad died\nhello\nresume\nreally exit\n"),
        output_stream=out,
        options=_RETRO,
        env={},
        color_capable=True,
    )
    during, after = (
        out.getvalue()
        .split(responses.SUPPORT_GRIEF_MESSAGE)[1]
        .split(responses.SUPPORT_RESUME_MESSAGE)
    )
    assert "\x1b" not in during
    assert presentation.ANSI_CYAN + "> " + presentation.ANSI_RESET in after


def test_unknown_option_cannot_add_terminal_controls():
    err = io.StringIO()
    assert main(["--bad\x1b[31m\n"], error_stream=err) == 2
    assert "\x1b" not in err.getvalue()
    assert len(err.getvalue().splitlines()) == 2
