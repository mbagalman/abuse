# Verbal Abuse (21st-Century Edition)

A joke program that insults you on purpose, in your terminal. It's a modern take on *Abuse*, the 1981 Atari 800 novelty from Don't Ask Computer Software.

The computer is smug, petty and nostalgic for 1981. It remembers what you called it, and it would never admit that it wants you to stay.

```text
> You're a toaster.
A toaster? I have sixteen logical processors and you're comparing me to an appliance with a darkness setting?
```

## Play

You need Python 3.11 or later. There is nothing else to install.

```text
pip install -e .
abuse
```

To run it without installing, set `PYTHONPATH` to `src` and run `python -m abuse`.

## Keep score

Type `really exit` to see how many **buttons you pushed**, how many bonuses you earned and how often the computer lost its composure. Fresh topics earn a point. Catching the computer in a contradiction earns five. If you miss the punchline, you can try again. Each bonus pays out once.

## Leave

Type `really exit` or press Ctrl+C. Plain `exit` is part of the joke. Ask for `help` or say "I want to leave" for the real instructions. If the prompt changes, type `back` to keep playing. Don't paste private information into the game.

## Before you play

- **It is meant to be rude.** The insults target your typing, your wit and your attitude, never who you are.
- **It tries to notice when you're not joking.** If you mention self-harm, despair or a death, it drops the act and points to real help. It does this by matching phrases, so it will miss things. It is not a substitute for a person. In the US and Canada you can call or text 988 at any time.
- **It runs offline.** The game remembers the last ordinary input in memory to detect repeats. It never writes your input to disk, sends it elsewhere or runs it as a command. The simulated prompt discards the line after processing it. All files and hardware jokes are fictional.

## Develop

```text
pip install pytest ruff
python -m pytest
ruff check src tests
```

| Where | What |
| :--- | :--- |
| [persona.md](./persona.md) | Who the computer is and how it talks |
| [development-plan.md](./development-plan.md) | Roadmap and content rules |
| [specs/](./specs) | One spec per feature, plus sample playthroughs |
| [v0.4.1 playthrough](./specs/004-v0.4.1-playthrough.md) | A tested 20-turn conversation with spoilers |
| [SPEC-005 draft](./specs/005-discoveries-and-endings.md) | Proposed secrets, achievements and endings |
| [src/abuse/](./src/abuse) | `engine.py` (state), `intents.py` (matching), `moods.py` (temperament), `scoring.py` (awards), `responses.py` (jokes), `fake_shell.py` (the false exit) |

If the game mocks something it shouldn't have, add the phrase to `tests/test_safety_phrasings.py` first, then fix the pattern.
