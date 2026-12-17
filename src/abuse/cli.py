"""Terminal I/O loop (injectable streams for clean testing)."""

from __future__ import annotations

import sys
from typing import TextIO

from abuse import responses
from abuse.engine import Engine


def run_cli(
    engine: Engine | None = None,
    input_stream: TextIO | None = None,
    output_stream: TextIO | None = None,
) -> int:
    """Run the interactive CLI loop and return an exit code (always 0 on clean exit)."""
    eng = engine if engine is not None else Engine()
    inp = input_stream if input_stream is not None else sys.stdin
    out = output_stream if output_stream is not None else sys.stdout

    def goodbye(line: str) -> None:
        print(f"\n{responses.SUPPORT_EXIT_MESSAGE}" if eng.state.in_support_mode else line, file=out)

    # One try around the whole session, so Ctrl+C is clean while printing as well as while reading.
    try:
        print(responses.BANNER, file=out)
        print(f"\n{eng.opening().message}\n", file=out)
        while True:
            out.write(eng.prompt)
            out.flush()
            line = inp.readline()
            if line == "":
                raise EOFError
            was_in_fake_shell = eng.state.in_fake_shell
            result = eng.respond(line.rstrip("\r\n"))
            if result.message:
                # A real shell prints no blank line between commands.
                compact = was_in_fake_shell and eng.state.in_fake_shell and not result.should_exit
                print(result.message, end="\n" if compact else "\n\n", file=out)
            if result.should_exit:
                return 0
    except KeyboardInterrupt:
        goodbye(responses.INTERRUPT_EXIT_LINE)
    except EOFError:
        goodbye(responses.EOF_EXIT_LINE)
    return 0
