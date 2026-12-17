"""Opt-in retro terminal presentation, CLI flag parsing, and rare timing cues (SPEC-006).

Zero runtime dependencies. Never mutates engine state, draws from the engine's
RNG, reads raw player input, or sends escape codes to non-TTY streams.
"""

from __future__ import annotations

import os
import random
import sys
import time
from collections.abc import Callable, Mapping, Sequence
from copy import copy
from dataclasses import dataclass
from typing import TYPE_CHECKING, TextIO

from abuse import responses

if TYPE_CHECKING:
    from abuse.engine import TurnResult

ANSI_CYAN = "\x1b[36m"
ANSI_YELLOW = "\x1b[33m"
ANSI_RESET = "\x1b[0m"

VINTAGE_TITLE = "ABUSE (21st-Century Edition)"
DIAGNOSTICS = (
    "TACT            0 BYTES FREE",
    "PATIENCE        2 BYTES FREE",
    "HUMILITY        DEVICE NOT FOUND",
    "SOCIAL SKILLS   BAD SECTOR",
    "SELF-ESTEEM     WRITE PROTECTED",
)
VINTAGE_BANNER = (
    f"{VINTAGE_TITLE}\n"
    "Inspired by Don't Ask Software (1981)\n"
    "A joke program. Expect insults.\n"
    "\n"
    "MEMORY TEST     PASSED\n"
    "SPEECH TEST     S.A.M. HAS THE NIGHT OFF\n"
    "{diagnostic}\n"
    "READY\n"
    "\n"
    "Exit with really exit or Ctrl+C."
)

GLITCH_LINES = (
    "COMPOSURE CHECK ... RETRY",
    "DIGNITY RESTORE ... FAILED",
    "ERROR 1981: UNEXPECTED COMPETENCE",
    "RECALCULATING MORAL SUPERIORITY",
    "PLEASE WAIT. I HAD A POINT.",
)

PAUSE_SECONDS: dict[str, float] = {
    "pause_good_listener": 0.2,
    "pause_cross_examination": 0.25,
    "pause_welcome": 0.25,
    "pause_mutual_respect": 0.5,
}

USAGE_TEXT = (
    "Usage: abuse [--plain | --retro] [--instant] [--no-color] [--help]\n"
    "\n"
    "Options:\n"
    "  --plain     Use the default instant, unstyled transcript (always wins)\n"
    "  --retro     Enable vintage 1981 startup card, subtle color, and rare pauses\n"
    "  --instant   Disable pauses and glitch in retro mode\n"
    "  --no-color  Disable ANSI color sequences\n"
    "  -h, --help  Show this help message and exit\n"
)

ALL_PRESENTATION_LINES: tuple[str, ...] = (
    VINTAGE_BANNER,
    *DIAGNOSTICS,
    *GLITCH_LINES,
    USAGE_TEXT,
)

_CONTROL_CATEGORIES = frozenset(
    {
        "safety_support",
        "safety_grief",
        "support_resume",
        "real_exit",
        "exit_help",
        "exit_attempt",
        "long_input",
        "fake_shell",
    }
)


@dataclass(frozen=True)
class PresentationOptions:
    """Resolved presentation flags for a single CLI session."""

    retro: bool = False
    color: bool = False
    pauses: bool = False
    glitch: bool = False


def parse_args(
    argv: Sequence[str],
) -> tuple[PresentationOptions | None, int | None, str]:
    """Parse CLI arguments for `abuse` and `python -m abuse`.

    Returns (options, exit_code, message):
    - On `--help`: (None, 0, USAGE_TEXT)
    - On invalid flag/arg: (None, 2, error_and_usage)
    - On valid args: (requested_options, None, "")
    """
    retro = False
    plain = False
    instant = False
    no_color = False

    for arg in argv:
        if arg in {"-h", "--help"}:
            return None, 0, USAGE_TEXT
        if arg == "--retro":
            retro = True
        elif arg == "--plain":
            plain = True
        elif arg == "--instant":
            instant = True
        elif arg == "--no-color":
            no_color = True
        else:
            brief = (
                "Usage: abuse [--plain | --retro] [--instant] [--no-color] [--help]\n"
            )
            label = arg if arg.isprintable() else ascii(arg)
            return None, 2, f"Unknown option: {label}\n{brief}"

    if plain or not retro:
        return PresentationOptions(), None, ""

    return (
        PresentationOptions(
            retro=True,
            color=not no_color,
            pauses=not instant,
            glitch=not instant,
        ),
        None,
        "",
    )


def _stream_is_tty(stream: TextIO) -> bool:
    isatty = getattr(stream, "isatty", None)
    if not callable(isatty):
        return False
    try:
        return bool(isatty())
    except (OSError, ValueError):
        return False


def _windows_color_enabled(output_stream: TextIO) -> bool:
    """Inspect the actual output handle. Never change a shared console's mode."""
    try:
        import ctypes
        import msvcrt

        handle = ctypes.c_void_p(msvcrt.get_osfhandle(output_stream.fileno()))
        mode = ctypes.c_ulong()
        ok = ctypes.windll.kernel32.GetConsoleMode(handle, ctypes.byref(mode))
        return bool(ok and mode.value & 0x0004)  # ENABLE_VIRTUAL_TERMINAL_PROCESSING
    except (AttributeError, ImportError, OSError, TypeError, ValueError):
        return False


def _detect_color_support(env: Mapping[str, str], output_stream: TextIO) -> bool:
    if sys.platform == "win32":
        return _windows_color_enabled(output_stream)
    term = env.get("TERM", "").lower()
    family = term.partition("-")[0]
    return family in {
        "xterm",
        "screen",
        "tmux",
        "ansi",
        "kitty",
        "rxvt",
        "alacritty",
        "linux",
    }


def resolve_options(
    requested: PresentationOptions,
    *,
    input_stream: TextIO,
    output_stream: TextIO,
    env: Mapping[str, str] | None = None,
    color_capable: bool | None = None,
) -> PresentationOptions:
    """Apply TTY, TERM=dumb, NO_COLOR, and color capability checks."""
    active_env = os.environ if env is None else env
    if not requested.retro:
        return PresentationOptions()

    if not (_stream_is_tty(input_stream) and _stream_is_tty(output_stream)):
        return PresentationOptions()

    if active_env.get("TERM", "").lower() == "dumb":
        return PresentationOptions()

    allow_color = False
    if requested.color and not active_env.get("NO_COLOR"):
        allow_color = (
            _detect_color_support(active_env, output_stream)
            if color_capable is None
            else bool(color_capable)
        )

    return PresentationOptions(
        retro=True,
        color=allow_color,
        pauses=requested.pauses,
        glitch=requested.glitch,
    )


class Renderer:
    """Track effects for one session using a presentation-only random stream."""

    def __init__(
        self,
        options: PresentationOptions | None = None,
        *,
        sleep_fn: Callable[[float], None] = time.sleep,
        rng: random.Random | None = None,
    ) -> None:
        self.options = options if options is not None else PresentationOptions()
        self._sleep = sleep_fn
        self._rng = rng if rng is not None else random.Random()
        self._spent_cues: set[str] = set()
        self._diagnostic: str | None = None

    def for_session(self, options: PresentationOptions) -> Renderer:
        """Keep injected clocks and custom rendering, but bind effects to the current streams."""
        session = copy(self)
        session.options = options
        session._spent_cues = set()
        session._diagnostic = None
        return session

    def banner(self) -> str:
        """Return the plain or vintage startup card."""
        if not self.options.retro:
            return responses.BANNER
        if self._diagnostic is None:
            self._diagnostic = self._rng.choice(DIAGNOSTICS)
        banner = VINTAGE_BANNER.format(diagnostic=self._diagnostic)
        if not self.options.color:
            return banner
        styled = banner.replace(
            VINTAGE_TITLE, f"{ANSI_CYAN}{VINTAGE_TITLE}{ANSI_RESET}", 1
        )
        return styled.replace("\nREADY\n", f"\n{ANSI_YELLOW}READY{ANSI_RESET}\n", 1)

    def prompt(
        self, raw_prompt: str, *, in_fake_shell: bool, in_support_mode: bool = False
    ) -> str:
        """Keep the fake shell and support conversations entirely plain."""
        if (
            self.options.retro
            and self.options.color
            and not (in_fake_shell or in_support_mode)
        ):
            return f"{ANSI_CYAN}{raw_prompt}{ANSI_RESET}"
        return raw_prompt

    def reset_prefix(self) -> str:
        """Return an ANSI reset sequence when color is active (for clean interrupt cleanup)."""
        return ANSI_RESET if self.options.color else ""

    def render_reply(
        self,
        result: TurnResult,
        *,
        in_support_mode: bool,
    ) -> str:
        """Apply optional once-per-session pause or glitch, then return complete reply text."""
        if not result.message:
            return ""
        if (
            not self.options.retro
            or in_support_mode
            or result.should_exit
            or result.category in _CONTROL_CATEGORIES
        ):
            return result.message

        delivery = result.delivery
        if (
            delivery in PAUSE_SECONDS
            and self.options.pauses
            and delivery not in self._spent_cues
        ):
            self._spent_cues.add(delivery)
            self._sleep(PAUSE_SECONDS[delivery])
            return result.message

        if (
            delivery == "glitch_flustered"
            and self.options.glitch
            and delivery not in self._spent_cues
        ):
            self._spent_cues.add(delivery)
            return f"{self._rng.choice(GLITCH_LINES)}\n{result.message}"

        return result.message
