"""Interactive input for the fictional prompt. Never ask the host shell for matches."""

from __future__ import annotations

import ctypes
import sys
from collections.abc import Callable
from ctypes import wintypes
from typing import TextIO

Complete = Callable[[str], tuple[str, ...]]

# Cooked Windows input moves Tab to the next stop. Stops are eight columns apart.
_TAB_COLUMNS = 8


class _ScreenInfo(ctypes.Structure):
    _fields_ = [
        ("size", wintypes._COORD),
        ("cursor", wintypes._COORD),
        ("attributes", wintypes.WORD),
        ("window", wintypes.SMALL_RECT),
        ("maximum", wintypes._COORD),
    ]


class CompletionCycle:
    """Keep matches only while editing this one input line."""

    def __init__(self, complete: Complete):
        self.complete = complete
        self.matches: tuple[str, ...] = ()
        self.index = 0

    def step(self, line: str, *, reverse: bool = False) -> str:
        if not self.matches or line != self.matches[self.index]:
            self.matches = self.complete(line)
            if not self.matches:
                return line
            self.index = len(self.matches) - 1 if reverse else 0
        else:
            self.index = (self.index + (-1 if reverse else 1)) % len(self.matches)
        return self.matches[self.index]


def echoed_tab_columns(origin: int, cursor: int, typed_length: int) -> int:
    """Return cells a processed console used to echo Tab, or 0 when it didn't.

    `origin` and `cursor` are absolute screen-buffer cells. `typed_length` is the
    ASCII width of the line without the Tab. A real echo lands 1 to 8 cells past
    that line. A wider gap is left alone so a bad measurement cannot blank the screen.
    """
    gap = cursor - (origin + typed_length)
    if 1 <= gap <= _TAB_COLUMNS:
        return gap
    return 0


def readline(inp: TextIO, out: TextIO, complete: Complete) -> str:
    """Leave ordinary streams, redirected input and non-console hosts alone."""
    if sys.platform != "win32" or inp is not sys.stdin or out is not sys.stdout:
        return inp.readline()
    try:
        if not inp.isatty() or not out.isatty():
            return inp.readline()
        console = _WindowsConsole(inp, out)
        if not console.can_complete():
            return inp.readline()
    except (AttributeError, ImportError, OSError, OverflowError, ValueError):
        # A pipe or an IDE may look interactive without supporting console I/O.
        return inp.readline()
    # The cooked read has the line. A later failure must not ask for another one.
    return console.read(CompletionCycle(complete))


def _bind_read_console(kernel: object, control: type[ctypes.Structure]) -> None:
    """Declare ReadConsoleW once. A test double has no ctypes prototype to set."""
    reader = kernel.ReadConsoleW
    if getattr(reader, "argtypes", None) is not None:
        return
    try:
        reader.argtypes = [
            wintypes.HANDLE,
            ctypes.POINTER(ctypes.c_wchar),
            wintypes.DWORD,
            ctypes.POINTER(wintypes.DWORD),
            ctypes.POINTER(control),
        ]
        reader.restype = wintypes.BOOL
    except AttributeError:
        return


class _WindowsConsole:
    """Use the console's native line editor, asking it to wake up on Tab."""

    def __init__(self, inp: TextIO, out: TextIO):
        import msvcrt

        self.kernel = ctypes.WinDLL("kernel32", use_last_error=True)
        self.kernel.GetConsoleMode.argtypes = [
            wintypes.HANDLE,
            ctypes.POINTER(wintypes.DWORD),
        ]
        self.kernel.GetConsoleMode.restype = wintypes.BOOL
        self.kernel.GetConsoleScreenBufferInfo.argtypes = [
            wintypes.HANDLE,
            ctypes.POINTER(_ScreenInfo),
        ]
        self.kernel.GetConsoleScreenBufferInfo.restype = wintypes.BOOL
        self.kernel.SetConsoleCursorPosition.argtypes = [
            wintypes.HANDLE,
            wintypes._COORD,
        ]
        self.kernel.SetConsoleCursorPosition.restype = wintypes.BOOL
        self.stdin = wintypes.HANDLE(msvcrt.get_osfhandle(inp.fileno()))
        self.stdout = wintypes.HANDLE(msvcrt.get_osfhandle(out.fileno()))
        self.info = _ScreenInfo()
        self.out = out

    def can_complete(self) -> bool:
        mode = wintypes.DWORD()
        return bool(
            self.kernel.GetConsoleMode(self.stdin, ctypes.byref(mode))
            and mode.value & 0x0002  # ENABLE_LINE_INPUT
            and mode.value & 0x0004  # ENABLE_ECHO_INPUT
            and self.kernel.GetConsoleScreenBufferInfo(
                self.stdout, ctypes.byref(self.info)
            )
        )

    def _capture_mark(self) -> tuple[int, int, int] | None:
        """Remember where this input line started, in screen-buffer cells."""
        if not self.kernel.GetConsoleScreenBufferInfo(
            self.stdout, ctypes.byref(self.info)
        ):
            return None
        width = self.info.size.X
        if width <= 0:
            return None
        cursor = self.info.cursor
        return (cursor.X, cursor.Y, width)

    def _back(self, count: int) -> None:
        """Move over printable ASCII, including wrapped lines, without emitting ANSI."""
        if not count:
            return
        if not self.kernel.GetConsoleScreenBufferInfo(
            self.stdout, ctypes.byref(self.info)
        ):
            raise ctypes.WinError(ctypes.get_last_error())
        pos = self.info.cursor
        width = self.info.size.X
        pos.Y, pos.X = divmod(max(0, pos.Y * width + pos.X - count), width)
        if not self.kernel.SetConsoleCursorPosition(self.stdout, pos):
            raise ctypes.WinError(ctypes.get_last_error())

    def _retract_tab(self, mark: tuple[int, int, int], typed_length: int) -> None:
        """Erase the cells Tab echoed, and leave the cursor at the end of the line."""
        if not self.kernel.GetConsoleScreenBufferInfo(
            self.stdout, ctypes.byref(self.info)
        ):
            raise ctypes.WinError(ctypes.get_last_error())
        width = self.info.size.X
        origin_x, origin_y, origin_width = mark
        if width <= 0 or width != origin_width:
            return
        cursor = self.info.cursor
        gap = echoed_tab_columns(
            origin_y * width + origin_x,
            cursor.Y * width + cursor.X,
            typed_length,
        )
        if not gap:
            return
        self._back(gap)
        self.out.write(" " * gap)
        self.out.flush()
        self._back(gap)

    def replace(self, old: str, new: str) -> None:
        # The native editor already displayed the prefix. Only draw the changed suffix.
        common = 0
        for a, b in zip(old, new):
            if a != b:
                break
            common += 1
        padding = max(0, len(old) - len(new))
        self._back(len(old) - common)
        self.out.write(new[common:] + " " * padding)
        self.out.flush()
        self._back(padding)

    def read(self, cycle: CompletionCycle) -> str:
        class ReadControl(ctypes.Structure):
            _fields_ = [
                ("length", wintypes.ULONG),
                ("initial", wintypes.ULONG),
                ("wake_mask", wintypes.ULONG),
                ("key_state", wintypes.ULONG),
            ]

        _bind_read_console(self.kernel, ReadControl)
        control = ReadControl(ctypes.sizeof(ReadControl), 0, 1 << ord("\t"), 0)
        buffer = ctypes.create_unicode_buffer(16384)
        count = wintypes.DWORD()
        try:
            mark = self._capture_mark()
        except (AttributeError, OSError):
            mark = None
        chunks: list[str] = []
        while True:
            ok = self.kernel.ReadConsoleW(
                self.stdin,
                buffer,
                len(buffer),
                ctypes.byref(count),
                ctypes.byref(control),
            )
            if not ok or not count.value:
                if ctypes.get_last_error() == 995:  # ERROR_OPERATION_ABORTED
                    raise KeyboardInterrupt
                return ""
            text = buffer[: count.value]
            if text.startswith("\x1a"):  # Windows EOF (Ctrl+Z, Enter)
                return ""
            if text.endswith(("\n", "\r")):
                return "".join(chunks) + text
            if not text.endswith("\t"):
                # An oversized paste is still one line for safety and turn counting.
                chunks.append(text)
                control.initial = 0
                continue
            line = text[:-1]
            new = (
                line
                if chunks
                else cycle.step(line, reverse=bool(control.key_state & 0x10))
            )
            if not chunks:
                try:
                    if mark is not None:
                        self._retract_tab(mark, len(line))
                    if new != line:
                        self.replace(line, new)
                except OSError:
                    # The cooked buffer still holds the line. Leave the display as it is.
                    pass
            # ReadConsoleW expects a count in UTF-16 code units for the existing text.
            buffer.value = new
            control.initial = len(new.encode("utf-16-le", "surrogatepass")) // 2
