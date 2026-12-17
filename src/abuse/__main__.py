"""CLI entry point for `abuse` and `python -m abuse`."""

from __future__ import annotations

import sys
from collections.abc import Sequence
from typing import TextIO

from abuse import presentation
from abuse.cli import run_cli


def main(
    argv: Sequence[str] | None = None,
    *,
    input_stream: TextIO | None = None,
    output_stream: TextIO | None = None,
    error_stream: TextIO | None = None,
) -> int:
    args = sys.argv[1:] if argv is None else argv
    out = output_stream if output_stream is not None else sys.stdout
    err = error_stream if error_stream is not None else sys.stderr

    options, exit_code, message = presentation.parse_args(args)
    if exit_code is not None:
        target = out if exit_code == 0 else err
        target.write(message)
        target.flush()
        return exit_code

    return run_cli(
        input_stream=input_stream,
        output_stream=output_stream,
        options=options,
    )


if __name__ == "__main__":
    raise SystemExit(main())
