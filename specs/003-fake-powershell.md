# SPEC-003 — The false exit

**Status** Draft for review, not implemented in v0.2.1.

## Intent

Let the terminal pretend to leave, then give itself away through a small fictional filesystem. The player should be able to explore the joke and get out immediately when they ask for help.

## Proposed flow

1. A normal `exit` or `quit` counts as an attempt and prints a short farewell followed by `PS C:\Users\Player>`. If the boredom exchange stalls the first attempt, the next attempt enters the simulation.
2. In the simulation, recognize a small set of commands as plain text. Support `dir` or `ls`, `cd`, `type` or `cat`, `whoami`, `help` or `Get-Help`, `cls` or `clear`, and a canned refusal for `rm` or `Remove-Item`. Unknown commands produce an invented error. Command names are case insensitive.
3. Keep positions and file contents in a fixed fictional directory tree. Reading the empty file prints nothing. If the player called the terminal a toaster, include a file about the incident. A complaint about a broken printer should leave no such record.
4. Count each simulated command as one turn and award zero points. Keep counting exit attempts across both prompts. Reveal the real exit on the third attempt and every later attempt.
5. From either prompt, `really exit` quits without adding a turn. Explicit exit questions and help commands give real instructions immediately. Ctrl+C and EOF exit cleanly. A support override leaves the fake prompt and clears any pending prank. Explicit resumption returns to normal conversation.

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

- [ ] State transitions, prompt rendering, counters and score match the proposed flow, including the boredom exception.
- [ ] Directory navigation, empty files and grudge-specific files work with fixed in-memory data alone.
- [ ] The simulation never runs commands, reads the host filesystem, inspects the environment or logs entered lines. Discard arguments after parsing. Never echo unknown input or save it as conversation memory.
- [ ] Pasted secrets, paths, command separators and control sequences produce only safe authored output. No host state changes.
- [ ] Safety, help, third-attempt discovery and real exit controls work in every directory. No prank follows a support override.
- [ ] Automated tests exercise the CLI with injected streams. Human playtesting checks the timing of the reveal and ease of leaving.
