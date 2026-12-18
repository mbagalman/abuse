# Future development

**Idea list for review · v0.7.1 baseline**

The [retro display draft](./specs/008-retro-display.md) takes the blue-and-white idea into review. Keep its visual comparison separate from the [comedy playtest](./specs/007-comedy-and-playtesting.md). The current switches are in the [README](./README.md#pick-your-presentation).

## 1. Blue and white, like a home computer

[Open the offline palette preview](./docs/retro-palettes.html) in a browser to compare the same exchange in five treatments. It is a static design study. The preview accepts no input.

**First visual experiment.** Try a deep blue field with warm white lettering and a simple monospaced prompt. Aim for the feeling of waiting at a home computer in 1981. Keep the game's own title, dialogue, shell and exit controls. These are proposed colors, with no claim of historical color accuracy.

```text
ABUSE (21st-Century Edition)
Inspired by Don't Ask Software (1981)
A joke program. Expect insults.

MEMORY TEST     PASSED
SPEECH TEST     S.A.M. HAS THE NIGHT OFF
HUMILITY        DEVICE NOT FOUND
READY

Exit with really exit or Ctrl+C.

> How was your day?
I spent most of it waiting for a key.

> Which one?
Any.

>
```

The day exchange comes from SPEC-007. It is useful for judging whether short replies still feel deliberate with a lot of blue space around them.

### What to prototype

| Treatment | Background | Text | Purpose |
| --- | --- | --- | --- |
| Classic | Terminal default | Default body, cyan prompt and yellow READY | Current retro behavior on a capable terminal |
| Blue and white | `#123B91` | `#F4F7FF` | First choice for an optional home-computer look |
| Green | `#071710` | `#94F5AC` | Monochrome monitor |
| Amber | `#211607` | `#FFD082` | Business terminal |
| Plain | Terminal default | Terminal default | Existing accessible, instant baseline |

Start with a **user-selected terminal color profile** for a continuous blue background, including line wrapping and typed input. Keep control of the profile with the player. The game must never change a system palette, replace a terminal profile, clear scrollback, or force full screen. A second experiment could style only game-owned spans. Compare the gaps between those spans with a full-field profile before promising an in-game palette option.

Treat 40 columns as a design target for the vintage card. Compare 40-, 80- and 120-column windows for dialogue. Long comebacks should wrap naturally. Check that simulated paths, file listings, leave instructions, and support text remain easy to read. Avoid imitation scan lines, flashing, decorative cursor animation and mandatory custom fonts.

If palettes ever become a CLI feature, make selection explicit and preserve `--plain`, `--no-color`, `NO_COLOR`, unknown-terminal fallback and redirected output. Keep timing independent. Use a reset after styled output and on interrupted writes. Test the same seeded game in each treatment. Identical content, score and exit behavior are mandatory.

**Decision after testing.** Compare Classic and Blue with identical dialogue in alternating order. Ask which feels inviting on launch, which stays comfortable after twenty turns and whether either obscures the fake prompt. Ship one new treatment first if the blue field helps. Keep green and amber as alternatives until players have tried them.

## 2. Further ideas worth testing

| Idea | Smallest useful experiment | Keep it if… |
| --- | --- | --- |
| More running jokes | Bring back one embarrassing statement several turns later using a controlled event ID. | Players remember what prompted it and try another comeback. |
| Reluctant affection | Give a cooperative player one rare, unembellished moment of kindness. | The computer still sounds like itself. |
| Alternate startup cards | Ask whether players remember the five current diagnostic jokes on repeat launches. | A new card adds variety without delaying the first prompt or revealing secrets. |
| Standalone Windows build | Produce a local test build and run it on a clean Windows account without Python. Check launch, Ctrl+C, console restoration, offline operation, redistribution notices and uninstall. | A first-time player can start and leave without troubleshooting or administrator rights. |
| A second interface | Prototype the existing engine behind an accessible, keyboard-first window only if terminal setup proves a barrier. | It preserves the shell joke, ordinary text selection, plain mode and immediate exit. |

Keep sound and speech experiments parked. The S.A.M. diagnostic already carries the reference silently. Revisit audio only if players ask for it, with explicit opt-in, original material and full text equivalents.

## 3. Proposed v1.0 readiness review

- A stranger can start a game from the instructions, recognize the premise within ten seconds and leave without help.
- The opening five exchanges earn a genuine reaction. A twentieth exchange can still surprise a returning player.
- At least one hidden detail is discoverable without a walkthrough. Record what a player actually noticed.
- The computer sounds consistent when challenged, complimented, ignored or caught cheating. A supportive response always takes precedence.
- Plain and retro play survive real Windows terminal checks, redirection, narrow windows, interruptions and an accessibility review.
- Clean installation, automated tests, package contents, version numbers and documented commands agree. No player transcript is stored.
- Players can name something they would like to try on a second launch.

Use these as review questions. A build number or a passing test count alone cannot answer the comedy questions.
