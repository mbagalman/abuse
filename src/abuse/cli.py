"""Terminal I/O loop for SPEC-001 (injectable streams for clean testing)."""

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

    print(responses.BANNER, file=out)
    opening = eng.opening()
    print(f"\n{opening.message}\n", file=out)

    while True:
        try:
            out.write("> ")
            out.flush()
            line = inp.readline()
            if line == "":
                # EOF reached on stream
                goodbye = (
                    f"\n{responses.SUPPORT_EXIT_MESSAGE}"
                    if eng.state.in_support_mode
                    else responses.EOF_EXIT_LINE
                )
                print(goodbye, file=out)
                return 0
            raw_text = line.rstrip("\r\n")
        except KeyboardInterrupt:
            goodbye = (
                f"\n{responses.SUPPORT_EXIT_MESSAGE}"
                if eng.state.in_support_mode
                else responses.INTERRUPT_EXIT_LINE
            )
            print(goodbye, file=out)
            return 0
        except EOFError:
            goodbye = (
                f"\n{responses.SUPPORT_EXIT_MESSAGE}"
                if eng.state.in_support_mode
                else responses.EOF_EXIT_LINE
            )
            print(goodbye, file=out)
            return 0

        result = eng.respond(raw_text)
        print(f"{result.message}\n", file=out)
        if result.should_exit:
            return 0
