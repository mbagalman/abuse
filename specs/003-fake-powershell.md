# SPEC-003 — The false exit

**Status** Implemented in v0.3.0, refined in v0.3.1 and extended with interactive completion in v0.6.1.

## Intent

Let the terminal pretend to leave, then give itself away through a small fictional filesystem. The player should be able to explore the joke and get out immediately when they ask for help.

## Flow

1. A normal `exit` or `quit` counts as an attempt and prints a short farewell followed by `PS C:\Users\Player>`. If the boredom exchange stalls the first attempt, the next attempt enters the simulation. The prank runs once per session; a later attempt only stalls.
2. In the simulation, recognize a small set of commands as plain text. Support `dir` or `ls`, `cd`, `type` or `cat`, `whoami`, `help` or `Get-Help`, `cls` or `clear`, and a canned refusal for `rm` or `Remove-Item`. Paths work as in a real shell (`cd ..`, `cd .`, `dir "Unfinished Projects"`). Unknown commands produce an invented error. Command names are case insensitive.
3. Keep positions and file contents in a fixed fictional directory tree. Reading the empty file prints nothing. If the player called the terminal a toaster, include a file about the incident. A complaint about a broken printer should leave no such record.
4. The player can always get back to the conversation, because the computer secretly wants them to. Any of these ends the prank and restores `> `:
   - `exit` or `quit`, which admits the trick and stalls (or reveals the real exit on the third attempt).
   - `resume`, `back` or `play`.
   - Talking to it (`hello`, `you suck`, `why are you like this`). It breaks character, then answers as usual and scores the turn. Anything that looks like a command, such as `git commit` or `python script.py`, stays in the simulation.
5. Count each simulated command as one turn and award zero points. Keep counting exit attempts across both prompts. Reveal the real exit on the third attempt and every later attempt.
6. From either prompt, `really exit` quits without adding a turn. Explicit exit questions and help commands give real instructions immediately. Ctrl+C and EOF exit cleanly. A support override leaves the fake prompt and clears any pending prank. Explicit resumption returns to normal conversation.

## Tab completion

In an interactive Windows console, the fake prompt uses the native line editor in both plain and retro mode. Tab edits the current line. Only Enter submits a command. Repeated Tab cycles forward through case-insensitive matches in alphabetical order. Shift+Tab cycles backward. Editing the line starts a fresh search. A miss leaves the input unchanged.

The cooked console echoes Tab out to the next 8-column stop before the read returns. Measure that gap from the cursor and erase only those cells before drawing the completion. Do this on a miss too, so the stop does not stay on screen. If console setup fails, read the stream normally. Once the cooked read has started, keep that line; do not ask for input a second time.

| Type before Tab | Expected result |
| --- | --- |
| `cd B` | `cd "Bad Decisions"` |
| `Get-C` | `Get-ChildItem`, then `Get-Content` |
| `type "Unfinished Projects"\n` | `type "Unfinished Projects\novel_chapter_1.txt"` |
| `gc ..\rea` from a subfolder | `gc ..\README.txt` |

Use the current fictional directory and the same session-dependent file list as `dir`. Navigation and listing commands offer directories. Reading and removal commands also offer files. Preserve a typed quote style and quote paths containing spaces. A completed directory can be extended by appending a separator and another partial name.

Never call a host shell or filesystem completer. Discard the completion cycle at the end of the line. Completion cannot read a file, consume a cue, increment a turn, change the score or unlock a title. Redirected streams, ordinary chat, support mode and unsupported consoles keep line-based input.

## Illustrative exchange

```text
> exit
Fine. Go accomplish something.

PS C:\Users\Player> dir
original_thoughts.txt
toaster_incident.txt
PS C:\Users\Player> type original_thoughts.txt
PS C:\Users\Player> type toaster_incident.txt
I have documented the incident.
PS C:\Users\Player> rm toaster_incident.txt
Access denied. This is evidence.
PS C:\Users\Player> help
You're still in the game. Type really exit or press Ctrl+C to leave.
```

## Acceptance tests

- [x] State transitions, prompt rendering, counters and score match the flow, including the boredom exception.
- [x] Directory navigation, empty files and grudge-specific files work with fixed in-memory data alone.
- [x] The simulation never runs commands, reads the host filesystem, inspects the environment or logs entered lines. Discard arguments after parsing. Never echo unknown input or save it as conversation memory.
- [x] Pasted secrets, paths, command separators and control sequences produce only safe authored output. No host state changes.
- [x] Safety, help, third-attempt discovery and real exit controls work in every directory. No prank follows a support override.
- [x] Automated tests exercise the CLI with injected streams.
- [x] Check completion for commands, aliases, relative and quoted paths, hidden file availability, cycling, missing paths and redirected input. Exercise the Windows console with Tab, Shift+Tab, Ctrl+C and Ctrl+Z.
- [ ] Human playtesting checks the timing of the reveal, how often talking ends the prank by accident, and ease of leaving.
- [x] Every route back to the conversation works, and real-looking commands do not trigger one.

## v0.3.1 refinements

- A greeting inside a command argument does not restart chat. Only conversational openings, whole short remarks, discovery phrases or explicit return requests such as `go back` can break the illusion. Ambiguous commands remain simulated. No line entered at the fake prompt becomes the previous input for repetition, even when it restarts conversation.
- Catching the impersonation earns five points from v0.4.0 (one in v0.3.1) and gets one authored response. “You're not PowerShell” opens “What gave me away?” for one turn. Try “The directory listing.” Explicit returns such as `back` score zero.
- `help?`, `help!`, `get me out of here` and `please stop the game` work at either prompt without changing directory. Safety and real exits still take priority.
- Each accused appliance gets its own file even when another grievance interrupts the joke. Shouting, a compliment, an apology, calling the computer a script, two silences or a second escape attempt can add other fictional records. File contents are authored constants. Reads and mock removals resolve the same path.
- From v0.4.0, common remarks such as `shut up`, `thanks` and `you suck :)` also count as talking. `stop`, `leave me alone` and `really exit?` get the real exit instructions at either prompt.
- Unknown commands escalate through four responses and then rotate. The first one still looks like a command error.

Compare the [original reveal](./003-v0.3.0-playthrough.md) with the [v0.3.1 playthrough](./003-v0.3.1-playthrough.md). Both are historical. [SPEC-004](./004-personality-and-scoring.md) adds moods and scoring.
