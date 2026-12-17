"""Terminal I/O loop (injectable streams and renderer for clean testing)."""

from __future__ import annotations

import sys
from collections.abc import Mapping
from typing import TextIO

from abuse import presentation, responses, shell_input
from abuse.engine import Engine
from abuse.presentation import PresentationOptions, Renderer


def run_cli(
    engine: Engine | None = None,
    input_stream: TextIO | None = None,
    output_stream: TextIO | None = None,
    *,
    options: PresentationOptions | None = None,
    renderer: Renderer | None = None,
    env: Mapping[str, str] | None = None,
    color_capable: bool | None = None,
) -> int:
    """Run the interactive CLI loop and return an exit code (always 0 on clean exit)."""
    inp = input_stream if input_stream is not None else sys.stdin
    out = output_stream if output_stream is not None else sys.stdout
    eng = engine
    active_renderer = None

    def goodbye(line: str) -> None:
        if eng is not None and eng.state.in_support_mode:
            print(f"\n{responses.SUPPORT_EXIT_MESSAGE}", file=out)
            return
        reset = active_renderer.reset_prefix() if active_renderer is not None else ""
        print(f"{reset}{line}", file=out)

    try:
        if eng is None:
            eng = Engine()
        requested = options or (
            renderer.options if renderer is not None else PresentationOptions()
        )
        resolved = presentation.resolve_options(
            requested,
            input_stream=inp,
            output_stream=out,
            env=env,
            color_capable=color_capable,
        )
        active_renderer = (
            renderer.for_session(resolved)
            if renderer is not None
            else Renderer(resolved)
        )

        print(active_renderer.banner(), file=out)
        print(f"\n{eng.opening().message}\n", file=out)
        while True:
            out.write(
                active_renderer.prompt(
                    eng.prompt,
                    in_fake_shell=eng.state.in_fake_shell,
                    in_support_mode=eng.state.in_support_mode,
                )
            )
            out.flush()
            if eng.state.in_fake_shell:
                line = shell_input.readline(inp, out, eng.shell_completions)
            else:
                line = inp.readline()
            if line == "":
                raise EOFError
            was_in_fake_shell = eng.state.in_fake_shell
            result = eng.respond(line.rstrip("\r\n"))
            rendered = active_renderer.render_reply(
                result,
                in_support_mode=eng.state.in_support_mode,
            )
            if rendered:
                # A real shell prints no blank line between commands.
                compact = (
                    was_in_fake_shell
                    and eng.state.in_fake_shell
                    and not result.should_exit
                )
                print(rendered, end="\n" if compact else "\n\n", file=out)
            if result.should_exit:
                return 0
    except KeyboardInterrupt:
        goodbye(responses.INTERRUPT_EXIT_LINE)
    except EOFError:
        goodbye(responses.EOF_EXIT_LINE)
    return 0
