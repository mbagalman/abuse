# Development Plan: 21st-Century *Abuse* (Working Title)

## 1. Project Vision

Reimagine Don't Ask Computer Software's 1981 Atari 800 novelty program *Abuse* for the 21st century: a sharp, mischievous, verbally "abusive" local CLI experience that preserves the irreverence, unpredictability, and fourth-wall-breaking humor of the original while feeling genuinely alive.

### Core Pillars
* **Unmistakable Personality, Not Generic Snark:** The computer is a recognizable character—defined in [persona.md](./persona.md)—with an inflated ego, quiet insecurities, petty grudges, 1981 nostalgia, self-contradictions, running jokes, and occasional moments of reluctant admiration. The player should be able to genuinely get under its skin.
* **Sharp Comedy Within Clear Guardrails:** We do **not** sanitize the humor into safe corporate-chatbot banter. Inside our strict non-identity boundaries, the computer should be biting, mischievous, petulant, and occasionally outrageous.
* **21st-Century Meta-Tricks:** Just as the 1981 original faked dropping users back to Atari BASIC (`LIST`) and Atari DOS, our centerpiece prank is a convincing **fake exit into a PowerShell-like prompt** (`PS C:\...>`), intercepting familiar commands (`dir`, `ls`, `Get-ChildItem`, `whoami`, `cls`, `rm`, `Get-Help`, `exit`, etc.) against a completely fictional filesystem.
* **Lightweight, Deterministic Architecture:** Fast, offline, reproducible Python with minimal dependencies. Design cleanly for future slices without building premature abstractions or frameworks.

---

## 2. Content & Safety Guardrails (Non-Negotiable Constraint)

Because the entire premise is verbal mockery, safety boundaries must be explicit, testable, and enforced in **every slice**.

### What Is Strictly Off-Limits
* Racial, ethnic, or nationality-based slurs or stereotypes
* Homophobic, transphobic, or gender/sexuality-based insults
* Sexism, misogyny, or body-shaming
* Ableism or mockery of disabilities/mental health
* Religious attacks or anything targeting protected characteristics or personal identity

### What *Is* Fair Game (The "Comedy Zone")
* **Tech & Competence Snark:** Mocking slow typing, repeated words, weak comebacks, questionable terminal commands, and keyboard bravado.
* **Absurdist & Cartoonish Insults:** Sharp, surreal, over-the-top roasts (punching at ego, wit, and behavior—never identity).
* **Meta / Fourth-Wall Humor:** Complaining about running on the user's hardware, disputing the score, pretending to file HR complaints, or mocking commands typed into the fake PowerShell.

### Additional Safety Protections
1. **User-Provided Text Sanitization:** When session memory or callbacks reference earlier player input (`SPEC-002+`), the engine must never blindly echo back slurs or offensive terms supplied by the player.
2. **Sensitive Conversations ("Drop the Act"):** If a player expresses genuine distress, grief, or thoughts of self-harm, the computer drops the persona immediately, enters a calm support state (never snapping back to mockery or delivering a hostile exit), and offers real-world help resources plus clean exit options.
3. **Fake Shell & Privacy Safety:** The simulated PowerShell (`SPEC-003`) **never** executes real shell commands, **never** touches real files, and **never** logs or persists input typed into the simulated prompt. Any jokes about RAM, browser tabs, or hardware are strictly fictional exaggerations—the app never inspects system processes or user data.

### Enforcement Strategy
* **Deterministic + Reviewed:** Deterministic rule/template authoring makes verification far easier than freeform generation, though keyword blocklists alone cannot guarantee contextual appropriateness—human review and scenario-based tests remain essential.
* **Continuous Safety Suite:** Safety tests live in every slice (not deferred to the end) and expand alongside each new feature.

---

## 3. Methodology: Spec-Driven Development (SDD)

Instead of heavyweight upfront BRDs, PRDs, and Tech Specs feeding a waterfall ticket backlog, we use **Spec-Driven Development**:

* **Living Specs as the Source of Truth:** Each vertical slice lives in a concise spec under `specs/` (e.g., `specs/001-core-loop.md`), paired with the living character bible in [persona.md](./persona.md).
* **Specs Define Contracts & Examples:** Every spec states:
  1. **Intent** (why this exists)
  2. **Behavior, Precedence & Edge Cases** (concrete input → output examples, Given/When/Then)
  3. **Safety & Constraints** (guardrails specific to that slice)
  4. **Acceptance Criteria** (directly translatable into automated `pytest` tests)
* **Vertical Slices, Not Layers:** Ship end-to-end playable slices early. Update specs alongside design changes so docs never drift from code.

---

## 4. Iterative Spec Roadmap

Safety verification is woven into **every** slice rather than isolated at the end.

| Priority | Specification | Purpose |
| :---: | :--- | :--- |
| **1** | `SPEC-001` | Core loop, persona baseline, session state, rule precedence, `TurnResult` contract, and safe exit |
| **2** | `SPEC-002` | Intent recognition, session memory, callbacks, typing/behavioral observations, and safe text-echoing |
| **3** | [`SPEC-003`](./specs/003-fake-powershell.md) | Fake PowerShell exit (`PS C:\...>`) with a fictional filesystem, command interception, and meta-pranks |
| **4** | [`SPEC-004`](./specs/004-personality-and-scoring.md) | Non-linear personality states (`Smug`, `Annoyed`, `Defensive`, `Flustered`, `Suspicious`, `Bored`, and fleeting `Reluctantly Impressed`), meaningful scoring, and progression |
| **5** | [`SPEC-005`](./specs/005-discoveries-and-endings.md) | Hidden Easter eggs, a fictional achievement file, running gags and alternate farewells |
| **6** | [`SPEC-006`](./specs/006-terminal-presentation.md) | Optional retro startup, colors, comic timing, a subtle glitch and a nod to *S.A.M.* |
| **7** | [`SPEC-007`](./specs/007-comedy-and-playtesting.md) | Cooperative play, the referee, delayed callbacks and two tested 20-exchange routes |
| **8** | [`SPEC-008` draft](./specs/008-retro-display.md) | Test a player-selected blue-and-white display, legibility and terminal compatibility |

The first seven slices are playable in v0.7.1. The [human comedy round](./specs/007-comedy-and-playtesting.md#5-human-playtest) and real-terminal accessibility checks remain open. Keep the display constant during the comedy round. See [future development](./future-development.md) for other palettes, Windows distribution and proposed v1.0 criteria.

---

## 5. Locked-In Decisions

1. **Target Platform:** **Local CLI** (runs directly in Windows Terminal / PowerShell).
2. **Language & Stack:** **Python** (standard library first for Slice 1; `pytest` for spec & safety tests; lightweight CLI libraries like `rich` / `prompt_toolkit` only when a slice actually needs them).
3. **Comeback Engine:** **Local / Deterministic** (fast, offline, reproducible, faithful to the 1981 original).
4. **Exit Controls:**
   * Typing **`really exit`** cleanly quits the app from any state (including inside the fake PowerShell).
   * **`Ctrl+C`** remains an unconditional emergency exit so the user is never genuinely trapped.
   * Repeated standard `exit` / `quit` attempts eventually reveal the `really exit` command.

---

## 6. Definition of Done (Per Spec)

A spec slice is complete when:
- [ ] The spec file in `specs/` is written and agreed upon.
- [ ] Automated `pytest` tests cover the spec's acceptance criteria, rule precedence, and edge cases.
- [ ] The content-safety test suite (including slice-specific scenarios) passes with zero violations.
- [ ] **Creative Acceptance Criterion:** Playtesting passes the 20-turn test:
  > *After twenty exchanges, does the player still want to know what the computer will say next?*
