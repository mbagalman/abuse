# SPEC-008 — Leave the cursor on

**Draft for review · Proposed v0.8.0 · Playable baseline v0.7.1**

Can the screen feel like a home computer waiting for its next instruction and still be comfortable after twenty turns?

[Open the offline palette study](../docs/retro-palettes.html) and switch between Classic and Blue and white. The study uses the same words in every treatment. It illustrates the intended look. It cannot show how a real console handles input, scrolling or selection.

## 1. Proposed release

Start with a **reversible, player-selected terminal profile** for a continuous blue field. Ship a short illustrated setup and rollback guide, a copyable color pair, an updated offline preview and a record of the terminal checks below. Use the existing retro card and controls. The game itself needs no new switch for this first experiment.

| Treatment | Background | Text | How to try it |
| --- | --- | --- | --- |
| Classic | Player's usual theme | Default body with cyan and yellow accents where supported | `abuse --retro` |
| Blue and white | Deep blue `#123B91` | Warm white `#F4F7FF` | Select the separate profile, then run `abuse --retro --no-color` |
| Plain | Player's usual theme | Terminal defaults | `abuse --plain` |

The values are an artistic choice. Avoid claims of authentic Atari color reproduction. Keep Green and Amber in the preview for later consideration. Keep the current title, diagnostics and surprise of the fake PowerShell.

### First minute

1. In a terminal that supports separate profiles, make an optional copy of the usual profile. Give the copy a recognizable name such as **Abuse Blue**. Leave the default profile alone.
2. In that copy only, select the two colors above. Check the cursor, selected text and typed letters against the blue. Keep the player's normal font, size and keyboard settings.
3. Start a tab using the copy. Run `abuse --retro --no-color` or `python -m abuse --retro --no-color`. Add `--instant` for immediate responses. The terminal supplies both colors. Disabling game color keeps the existing cyan and yellow accents out of the way.
4. Leave with `really exit` or Ctrl+C. The tab stays blue because the profile belongs to the terminal. Return to the usual tab or close the separate tab. The guide should explain how to remove the optional copy.

If the terminal lacks separate profiles, keep the usual theme and offer the offline study. No administrator access, profile installation, font download or configuration change is required to play.

### A scene to judge at 40 columns

```text
READY

Exit with really exit or Ctrl+C.

> How was your day?
I spent most of it waiting for a key.

> Which one?
Any.

> Was it worth it?
Ask me when you leave.

> really exit
It was.
```

This excerpt omits the randomized opening and the factual summary. Let the player find the short replies easily. No new timing cue, artificial typing delay or animated cursor. For the longer test, follow the [combative route](./007-v0.7.1-combative-playthrough.md) through the file listing and the report. Watch what happens when the path wraps.

## 2. Where the color belongs

A profile colors the whole field, including unused cells, input echo and wrapped lines. Styling only the strings the game writes leaves visible gaps. It also cannot reliably style typed text without keeping terminal attributes active while waiting for input.

**Optional second experiment, subject to review.** If people like Blue but cannot set it up, prototype styling only the vintage card and ordinary prompt in the [renderer](../src/abuse/presentation.py). Compare the result with the full field. A future option would need an explicit name, capability detection, help text and tests for conflicting flags. This draft reserves no flag. A strip of blue behind a prompt should be described as an accent.

Do not change a system palette, the default profile, the console mode or the window size. Do not clear the screen, erase scrollback, switch buffers, paint rows of spaces or intercept ordinary keyboard input for styling. Keep the existing Windows completion editor isolated to the simulated prompt. Avoid sound, scan lines, flicker, custom fonts and cursor tricks.

## 3. Compatibility contract

Keep [SPEC-006](./006-terminal-presentation.md) in force. The following rules describe output owned by the game. A player-selected theme remains visible even in plain mode.

| Situation | Required game behavior |
| --- | --- |
| No flags or `--plain` in any order | Instant plain output. Plain wins over retro. |
| `--retro` on a capable interactive terminal | Existing vintage card, diagnostics, optional accents and timing. |
| `--no-color`, nonempty `NO_COLOR` or no color capability | No game-generated color escapes. Retro timing remains independent. |
| `--instant` | No pauses or glitch. Keep the selected card and permitted colors. |
| Either stream redirected or `TERM=dumb` | Plain output without styling, delays, glitch or vintage card. |
| Simulated shell, exit instructions and support | Keep text and paths legible without any color cue. No added styling or delays. Support keeps its own goodbye. |
| Ctrl+C, EOF, real exit or interrupted write | Preserve immediate exit. Reset any active game styling. Never reset the player's chosen profile. |

Keep presentation independent of the engine and its random generator. The same seed and input script must produce the same prompts, dialogue, events, moods, achievements, score, summary, farewell and final gameplay random state. Only existing presentation differences are permitted. Preserve the maximum of four pauses totaling 1.2 seconds and one glitch per session.

## 4. Acceptance and playtest

### Automated

- [ ] Check the guide's two launch forms and flag combinations. Verify the preview works offline with keyboard selection, visible focus, text labels and a readable narrow layout.
- [ ] Check the preview color values against the guide. Measure the foreground and background contrast, targeting at least 7:1. Inspect selection and cursor visibility separately on real hardware.
- [ ] Keep startup lines within 40 columns. Allow dialogue and paths to wrap naturally. Preserve copyable text, prompt spacing and the compact shell listing.
- [ ] Replay the [nostalgia](./005-v0.5.1-nostalgia-playthrough.md), [respect](./005-v0.5.1-respect-playthrough.md), [cooperative](./007-v0.7.1-cooperative-playthrough.md) and [combative](./007-v0.7.1-combative-playthrough.md) scripts with real TTY capability simulated. Verify retro actually ran before comparing outputs. Check redirection separately.
- [ ] Keep the compatibility matrix and the [release check](../tools/check_release.py) green. Include the guide and preview in the source package. Any optional renderer experiment must pass the same checks before consideration.

### Real terminals and readers

- [ ] Try Windows Terminal, a Windows console without color support and a non-Windows terminal. Compare light and dark defaults with the separate blue profile at 40, 80 and 120 columns. Record terminal, width, mode, outcome and any unreadable text.
- [ ] Check typing, selection, scrollback, long replies, help, support, Ctrl+C, EOF and both exits. In an interactive Windows console try `cd B` + Tab, cycle with Tab and Shift+Tab, then edit the completed path. Confirm the original tab still looks and behaves as before.
- [ ] Check enlarged text, keyboard-only operation and a screen reader. Verify prompt changes and exit instructions remain understandable without seeing color. Keep plain mode easy to find.
- [ ] Run this comparison separately from the [comedy round](./007-comedy-and-playtesting.md#5-human-playtest). Invite newcomers and returning players, including someone familiar with early home computers and someone without that association. Alternate which look comes first. Match dialogue, width, font and timing. Use instant mode in both conditions if preferred.
- [ ] Ask which screen invited a first response, where the eye went after “Any.”, whether the shell transition made sense and which screen stayed comfortable. Note setup problems and early exits with permission. Keep notes anonymous and omit player input.

**Release decision.** Recommend Blue only if people can select and leave it unaided, still read the prompt and find the exit, and prefer it for more than the startup card. Fix any legibility or accessibility regression before recommending it. If setup is the sticking point, compare the limited accent experiment. If Classic reads better, retain the palette study as an optional reference.

## 5. Decisions for review

1. Is an optional terminal profile and setup guide enough for v0.8.0, or should a game-controlled accent prototype be part of the review?
2. Does the simulated shell work better when it inherits the same blue field? A profile applies to the entire tab, including the real shell after exit.
3. Is Blue worth recommending after a full session? Keep Classic as the default retro presentation until players have tried both.
