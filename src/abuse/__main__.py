"""CLI entry point for `python -m abuse`."""

from __future__ import annotations

from abuse.cli import run_cli


def main() -> None:
    raise SystemExit(run_cli())


if __name__ == "__main__":
    main()
