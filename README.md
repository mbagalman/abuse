# Verbal Abuse (21st-Century Edition)

A joke program that insults you on purpose, in your terminal. It's a modern take on *Abuse*, the 1981 Atari 800 novelty from Don't Ask Computer Software.

The computer is smug, petty and nostalgic for 1981. It remembers what you called it, and it would never admit that it wants you to stay.

```text
> You're a toaster.
A toaster? I have sixteen logical processors and you're comparing me to an appliance with a darkness setting?
```

## Play

**v0.7.1** runs offline on Python 3.11 or later. From the repository root, install the game in editable mode with the following commands.

```text
python -m pip install -e .
abuse
```

To play directly from the checkout in PowerShell, use these two lines.

```powershell
$env:PYTHONPATH = "src"
python -m abuse --retro
```

### Pick your presentation

| Installed command | Python module | What you'll see |
| --- | --- | --- |
| `abuse` | `python -m abuse` | Plain text and instant replies |
| `abuse --retro` | `python -m abuse --retro` | Vintage startup card, color where supported, rare pauses and at most one comic glitch |
| `abuse --retro --instant` | `python -m abuse --retro --instant` | Vintage card and optional color, with all pauses and glitches off |
| `abuse --retro --no-color` | `python -m abuse --retro --no-color` | Vintage card and comic timing in unstyled text |
| `abuse --retro --instant --no-color` | `python -m abuse --retro --instant --no-color` | Vintage card only |
| `abuse --plain` | `python -m abuse --plain` | Force the default presentation, even alongside `--retro` |
| `abuse --help` | `python -m abuse --help` | Show the options and quit |

Retro mode keeps the same dialogue, scoring and endings. The startup joke varies and fits 40 columns. Four possible pauses add up to at most 1.2 seconds per game. Support conversations are always plain and immediate.

**Missing color or the retro card?** Use an interactive terminal. Redirecting either input or output, or setting `TERM=dumb`, selects plain mode. A nonempty `NO_COLOR` disables color. On Windows the game only uses color if the console already has virtual terminal processing enabled. It leaves your settings alone.

## Try a different approach

Offer a truce. Ask how its day went. Ask who keeps score, then challenge the referee. If a joke falls flat, try “Another one” or tell it you've heard that one. The computer pays attention to the reply immediately after a question. A few things it remembers until you leave.

## Keep score

Type `really exit` to see how many **buttons you pushed**, how many bonuses you earned and how often the computer lost its composure. Fresh topics earn a point. Catching the computer in a contradiction earns five. If you miss the punchline, you can try again. Each bonus pays out once.

Some exchanges also earn hidden titles and change the computer's farewell. Listen for little hints when it reminisces or gets defensive. Discoveries last until you close the game.

## Leave

Type `really exit` or press Ctrl+C. Plain `exit` is part of the joke. Say “Please stop insulting me” or “I want to leave” at either prompt for straightforward exit instructions. If the prompt changes, type `back` to keep playing. Don't paste private information into the game.

### Exploring the fake PowerShell

At the simulated `PS C:\Users\Player>` prompt in an interactive Windows console, try typing `cd B` and pressing **Tab**. The game fills in `cd "Bad Decisions"`. Press **Enter** to change folders. Type `cd ..` to come back.

Tab also completes commands, aliases and fictional filenames. Try `Get-C` or `type R`. Press **Tab** again to cycle through matches or **Shift+Tab** to go backward. Only the game's fictional directory is searched. Completion works in plain and retro modes. Other platforms, redirected streams and consoles without Windows line editing keep ordinary text input.

## Before you play

- **It is meant to be rude.** The insults target your typing, your wit and your attitude, never who you are.
- **It tries to notice when you're not joking.** If you mention self-harm, despair or a death, it drops the act and points to real help. It does this by matching phrases, so it will miss things. It is not a substitute for a person. In the US and Canada you can call or text 988 at any time.
- **It runs offline.** The game remembers the last ordinary input in memory to detect repeats. It never writes your input to disk, sends it elsewhere or runs it as a command. The simulated prompt discards the line after processing it. All files and hardware jokes are fictional.

## Develop

```text
python -m pip install pytest ruff build
python -m pytest
python -m ruff check src tests tools
python tools/check_release.py
```

The release check builds a source archive and wheel in a temporary directory. It checks for missing tests and replay files, runs pytest from the unpacked archive, then installs the wheel offline in a fresh environment and exercises both launchers. Use `--no-isolation` with locally installed build requirements. To keep distribution files, run `python -m build` separately. CI runs on Windows and Ubuntu with Python 3.11 and 3.14.

| Where | What |
| :--- | :--- |
| [persona.md](./persona.md) | Who the computer is and how it talks |
| [development-plan.md](./development-plan.md) | Roadmap and content rules |
| [specs/](./specs) | One spec per feature, plus sample playthroughs |
| v0.5.1 playthroughs | Tested [nostalgia](./specs/005-v0.5.1-nostalgia-playthrough.md) and [mutual respect](./specs/005-v0.5.1-respect-playthrough.md) routes with spoilers |
| [SPEC-005](./specs/005-discoveries-and-endings.md) | Secrets, achievements and seven special farewells |
| [SPEC-006](./specs/006-terminal-presentation.md) | Retro presentation and accessibility rules |
| [SPEC-007](./specs/007-comedy-and-playtesting.md) | Conversation changes and the pending human playtest |
| v0.7.1 playthroughs | Tested [cooperative](./specs/007-v0.7.1-cooperative-playthrough.md) and [combative](./specs/007-v0.7.1-combative-playthrough.md) routes with spoilers |
| [SPEC-008 draft](./specs/008-retro-display.md) | Proposed blue-and-white retro display and [offline palette preview](./docs/retro-palettes.html) |
| [Future development](./future-development.md) | Blue-and-white screen concept, other palettes, distribution and v1.0 goals |
| [src/abuse/](./src/abuse) | `engine.py` (state), `intents.py` (matching), `moods.py` (temperament), `scoring.py` (awards), `discoveries.py` (secrets and endings), `responses.py` (jokes), `fake_shell.py` (the false exit), `shell_input.py` (Tab completion), `presentation.py` (terminal effects) |

If the game mocks something it shouldn't have, add the phrase to `tests/test_safety_phrasings.py` first, then fix the pattern.
