"""Build fresh distributions, replay the packaged tests and smoke-test the wheel."""

import argparse
import os
import subprocess
import sys
import tarfile
import tempfile
import venv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def check_launchers(wheel: Path, work: Path) -> None:
    env = os.environ.copy()
    env.pop("PYTHONPATH", None)
    env.pop("PYTHONHOME", None)
    install = work / "venv"
    venv.create(install, with_pip=True)
    windows = os.name == "nt"
    scripts = install / ("Scripts" if windows else "bin")
    python = scripts / ("python.exe" if windows else "python")
    command = scripts / ("abuse.exe" if windows else "abuse")
    subprocess.run(
        [python, "-m", "pip", "install", "--no-index", "--no-deps", wheel],
        cwd=work,
        env=env,
        check=True,
    )
    for launch in ([python, "-m", "abuse"], [command]):
        for flags in (["--help"], [], ["--retro"], ["--plain", "--retro"]):
            result = subprocess.run(
                [*launch, *flags],
                cwd=work,
                env=env,
                input="hello\nreally exit\n",
                text=True,
                capture_output=True,
                check=True,
                timeout=15,
            )
            expected = "Usage:" if flags == ["--help"] else "Session summary: 1 turn |"
            if (
                expected not in result.stdout
                or "\x1b" in result.stdout
                or "READY" in result.stdout
            ):
                raise RuntimeError(
                    f"Unexpected redirected output for {launch} {flags}: {result.stdout!r}"
                )
    print(f"Both installed launchers passed for {wheel.name}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--no-isolation", action="store_true", help="Use local build dependencies"
    )
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(dir=ROOT, prefix="release-check-") as temp:
        work = Path(temp)
        dist = work / "dist"
        build = [sys.executable, "-m", "build", "--outdir", str(dist)]
        if args.no_isolation:
            build.append("--no-isolation")
        # The default build creates the wheel from the source archive.
        subprocess.run(build, cwd=ROOT, check=True)
        (archive,) = dist.glob("*.tar.gz")
        (wheel,) = dist.glob("*.whl")
        unpacked = work / "unpacked"
        with tarfile.open(archive) as source:
            source.extractall(unpacked, filter="data")
        (project,) = unpacked.iterdir()
        for pattern in ("tests/**/*.py", "specs/**/*.md"):
            for path in ROOT.glob(pattern):
                if not (project / path.relative_to(ROOT)).is_file():
                    raise RuntimeError(
                        f"Missing from {archive.name}: {path.relative_to(ROOT)}"
                    )
        subprocess.run(
            [sys.executable, "-I", "-m", "pytest", "-q"], cwd=project, check=True
        )
        check_launchers(wheel, work)


if __name__ == "__main__":
    main()
