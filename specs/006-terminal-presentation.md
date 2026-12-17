# SPEC-006 — A little stage fright

**Draft for review · Proposed v0.6.0 · Slice 6 of 6**

The playable baseline is [v0.5.1](./005-discoveries-and-endings.md). The options and examples below are proposals. No presentation flags ship in v0.5.1.

## 1. What should a player notice?

The terminal snaps back immediately when it feels confident. The first time it has to admit it likes someone, it hesitates. A player who remembers typing BASIC into a home computer should recognize a few familiar touches. A player who has never seen one should still know what to type and how to leave.

The [20-turn respect route](./005-v0.5.1-respect-playthrough.md) is the main listening test. Read this exchange aloud.

```text
> Thank you.
For what?

> For keeping me company.
...I was already running.

> Still.
You're welcome.

> I'd argue with you again, too.
...Good.
```

Try a short hesitation before “You're welcome.” and half a second before “…Good.” Leave the last line alone. No beep, applause or achievement notice. If both pauses feel labored, keep only the second.

## 2. Decisions for review

| Question | Proposed default | Why |
| --- | --- | --- |
| What happens on a normal launch? | Keep the existing instant, plain transcript. | Existing shortcuts, screen readers, pipes and tests keep working. |
| How does a player try the new presentation? | One opt-in preset, `--retro`, on both entry points. | Give the whole experience a single switch. |
| Can a player keep the colors without the pauses? | Yes, with `--retro --instant`. Offer `--no-color` independently. | Let players control timing and contrast separately. |
| How close to 1981? | A short original startup card, a simple palette and one optional text glitch. | Evoke the period while preserving the modern conversation. |
| What about sound? | Silent throughout. A fictional speech diagnostic nods to S.A.M. | No device access, speech assets, bell or volume surprises. |
| How often should the computer hesitate? | At most four times across an entire session. | Make a hesitation feel like a rare lapse in composure. |

## 3. Launch contract

Support identical arguments for `abuse` and `python -m abuse`. The following commands are examples for the proposed release.

| Command | Startup | Color | Pauses | Glitch |
| --- | --- | --- | --- | --- |
| `abuse` or `abuse --plain` | Current | Off | Off | Off |
| `abuse --retro` | Vintage | If supported | On | At most one |
| `abuse --retro --instant` | Vintage | If supported | Off | Off |
| `abuse --retro --no-color` | Vintage | Off | On | At most one |
| `abuse --retro --instant --no-color` | Vintage | Off | Off | Off |

1. If **either** stream is redirected or lacks a usable `isatty()`, select the existing plain presentation for the whole session. Do the same for `TERM=dumb`. When only color support is uncertain, omit color.
2. An explicitly selected `--plain` always wins, regardless of flag order. `--instant` and `--no-color` can only remove effects. A nonempty `NO_COLOR` environment setting disables color. Keep environment checks in the CLI.
3. `--help` prints unstyled usage and exits successfully before the banner. Invalid options print brief usage to stderr and return status 2. Neither starts a game. In-game `help` keeps its current behavior.
4. No preference file, profile, installation prompt, or new dependency. No extra question at startup. No changes to the first player turn or to what counts as a command.

## 4. Vintage startup and palette

A single static card replaces the existing banner in retro mode. Keep the game title, historical credit, playful warning and real exit instructions visible. Print it once, without a timed boot sequence, followed by the existing seeded opening and the usual prompt.

```text
ABUSE (21st-Century Edition)
Inspired by Don't Ask Software (1981)
A joke program that insults you on purpose.

MEMORY TEST     PASSED
SPEECH TEST     S.A.M. HAS THE NIGHT OFF
TACT            0 BYTES FREE
READY

Type really exit or press Ctrl+C to leave.
```

Use short ASCII lines and allow ordinary terminal wrapping. Treat the diagnostics as fixed jokes. Never query real hardware or copy a historical boot screen. The BASIC Easter egg still requires the player to discover it.

Use the terminal's default background and body color. Try cyan for the title and ordinary prompt and yellow for the word READY. Keep the text of both prompts intact. Style each span with a reset before returning control to the player. Never rely on hue to communicate state. Do not recolor player input, the fictional shell, support messages, controls or the session summary.

Use only basic foreground and reset sequences on terminals known to support them. Avoid cursor movement, erasure, alternate screens, title changes, flashing, and hidden cursor state. Never send terminal escapes to a redirected stream. A narrow terminal should still be usable at 40 columns.

## 5. Timing and a single optional glitch

Apply a pause **before** a complete authored reply, never between characters. Keep input echo, prompts and the opening immediate. Give the renderer a controlled delivery cue with the resolved reply. Do not match arbitrary message text or draw from the engine's random stream.

| Resolved moment | Proposed delay |
| --- | ---: |
| First sincere reassurance earns Good Listener | 200 ms |
| First successful contradiction earns Cross-Examination | 250 ms |
| First “You're welcome.” after the company exchange | 250 ms |
| Mutual Respect receives “…Good.” | 500 ms |
| Every other reply, including repeated exchanges | 0 ms |

Each cue can pause once per session, for a combined maximum of 1.2 seconds. A spoken return at the fictional prompt may include the Mutual Respect beat. Ordinary simulated commands remain instant. Print an entire reply in one operation whenever practical. No spinner, artificial typing, background worker, input polling or discarded keystrokes.

**Optional glitch for review.** On the first transition into Flustered caused by an ordinary insult, the renderer may add one short, static line above the response.

```text
COMPOSURE CHECK ... RETRY
```

Only the first qualifying transition is eligible. Skip it for any special reply, callback, cue, secret, command or delay. Never replace dialogue or corrupt characters. Give the glitch no gameplay effect. Omit it if a playtest finds it distracting or if it makes the otherwise hidden mood too obvious.

## 6. Engineering and exit guarantees

- Parse options in `__main__.py`. Keep `run_cli()` usable with injected streams and its existing plain defaults. Build a small renderer in `presentation.py` with an injectable sleep function and capability flags.
- The engine continues to own rules, content selection, score, memory and prompt transitions. If a delivery identifier is needed, give it a neutral default on `TurnResult`. Keep delays, styling and terminal checks outside the engine. The renderer must never read the player's raw line.
- Preserve the output order, the compact directory listing and the single fictional shell visit. Keep all new authored text in the content safety checks. No game input may be executed, saved, or embedded into presentation strings.
- Handle support entry, support replies, resume, help, oversized input, all exits, EOF and Ctrl+C immediately. No effect may precede or follow these responses. Keep any partially printed styling reset. Never print a farewell joke or statistics in support mode.
- Keep the existing session-wide interrupt handler around startup, the injected wait, printing and input. Ctrl+C during a pause cancels the pending line and ends the session cleanly. Never swallow an interrupt while probing terminal support. No extra prompt or confirmation on shutdown.
- An unsupported color capability falls back to unstyled text. A failed write must never call `respond()` a second time. Preserve plain output for redirected and noninteractive runs, including the existing compact shell layout.

## 7. Acceptance criteria

- [ ] Exercise both entry points, all combinations in the launch table, conflicting flags in both orders, `--help` and a bad option.
- [ ] Cover a real console, fake TTY streams, redirected input and output separately, a stream without `isatty()`, `TERM=dumb`, `NO_COLOR` and an unknown color capability. Assert zero escape bytes and zero waits on plain routes.
- [ ] Replay the [nostalgia](./005-v0.5.1-nostalgia-playthrough.md) and [respect](./005-v0.5.1-respect-playthrough.md) scripts. Compare the engine's replies, prompts, final state, achievements, random state and score across modes. Assert the plain CLI transcript is unchanged. In retro mode, account for the banner, styling and optional glitch separately.
- [ ] With a recording clock, verify exact delay order, once-only limits and the 1.2-second maximum. Confirm that tests never sleep in real time. An ordinary 20-turn exchange without qualifying moments runs instantly.
- [ ] Interrupt during the card, a pause, color output, input and the fake shell. Verify clean termination, usable terminal colors and no delayed line after exit. Repeat in support mode. Check EOF and `really exit` at both prompts.
- [ ] Confirm that no animation, color or cue reveals an unearned title, hides an exit instruction, or decorates a support reply. Check that the glitch occurs at most once and never interrupts a setup or payoff.
- [ ] Run the full test suite and lint checks. Manually compare Windows Terminal in light and dark themes, plain redirected output, a narrow window and a screen reader.
- [ ] Ask a first-time player and a returning player to try twenty exchanges each. Swap which presentation they try first. Record which pause helped a joke, when they wanted the next prompt sooner, and whether the startup made them want to explore. Keep the existing creative acceptance question from the [development plan](../development-plan.md).

**Outside this slice** are speech synthesis, full-screen emulation, changing terminal settings, persistent profiles, new score rules, additional endings and any real operating-system interaction by the fictional shell.
