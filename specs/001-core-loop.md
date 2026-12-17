# SPEC-001: Core Conversational Loop & Persona

**Status:** Implemented in v0.1.1. SPEC-002 and SPEC-003 extend it, and [SPEC-004](./004-personality-and-scoring.md) replaces its scoring.  
**Slice:** 1 of 6  
**Depends On:** [persona.md](../persona.md)

---

## 1. Intent

Establish the playable foundation of the 21st-century *Abuse* CLI in Python: a lightweight, testable conversational loop with a sharp, unmistakable persona, clear rule precedence, structured `TurnResult` responses, session state tracking, and reliable safety and exit behavior.

Slice 1 deliberately uses **Python's standard library only** (plus `pytest` for tests) and keeps parsing/responses straightforward so we lock in the voice, state contract, and test harness before adding smart intent/memory (`SPEC-002`) and the fake PowerShell trap (`SPEC-003`).

---

## 2. Persona & Voice Reference

The full character bible—including the computer's core secret (it secretly wants the player to stay), traits, 8 creative principles, comedic variety, and five sample conversations (including a 20-turn `SPEC-001`-only demo)—lives in [persona.md](../persona.md).

For Slice 1, all lines in `responses.py` must:
* Sound unmistakably like a bitter, aging, hyper-egotistical computer—**never** like a generic Reddit troll or a polite corporate chatbot.
* Vary cadence and form (from single-word deadpan to fake technical errors to 1–2 crisp sentences).
* Treat any references to RAM, browser tabs, or hardware as **purely fictional exaggerations** (the app never inspects system processes, browser tabs, or user data).
* Respect every safety guardrail in Section 2 of [development-plan.md](../development-plan.md) (zero identity-based attacks).

---

## 3. Input Normalization & Rule Precedence

### 3.1 Input Normalization
To keep matching predictable across platforms and typing styles:
* **Raw text** is preserved for future slices (`SPEC-002+` for shouting/typo detection), while **normalized text** is computed by:
  1. Stripping leading and trailing whitespace.
  2. Collapsing internal runs of whitespace into a single space.
  3. Lowercasing for command and repetition comparisons (punctuation is preserved for repetition comparisons so `"no"` and `"no?"` are distinct, while `"  No  "` and `"no"` match).
* **Exceptionally long input:** If raw input exceeds **500 characters**, the engine does not crash or echo the wall of text; it routes directly to `long_input` and **excludes** the oversized input from `last_non_empty_input` so truncation can never create false repetition matches.

### 3.2 Explicit Evaluation Order
Every user input is evaluated strictly in this order (higher priority wins):

```text
1. Distress / self-harm de-escalation   ("drop the act" safety override + sticky support state)
2. Real exit                            (`really exit`)
3. Explicit exit-help request           (e.g., "how do I exit", "how do I get out", "how do I quit")
4. Standard exit attempt                (`exit`, `quit`)
5. Empty input                          (blank or whitespace-only)
6. Exceptionally long input             (> 500 characters)
7. Immediate repetition                 (same normalized text as previous non-empty turn)
8. [Reserved: SPEC-005 Special commands / Easter eggs]
9. [Reserved: SPEC-002 Recognized conversational intent & callbacks]
10. [Reserved: SPEC-002 Typing & behavioral observations]
11. Generic fallback                    (curated persona retorts)
```

> **Extensibility note for `SPEC-002+`:** Precedence decides *which category* handles a turn, while session memory may influence *which response* is chosen inside that category (for example, a context-sensitive response to an empty input right after the computer says *"I need a second"*).

---

## 4. Behavior & Edge Cases

### 4.1 Startup
* **Given** the user launches `python -m abuse`.
* **When** the session starts.
* **Then** the CLI displays:
  1. A concise retro-modern title banner (nodding to 1981 *Abuse*).
  2. An opening jab from the computer (`category="opening"`).
  3. The input prompt (`> `).
* Startup does **not** increment `turn_count`.

### 4.2 Normal Conversational Turn (Generic Fallback in Slice 1)
* **Given** an active session (not in support mode).
* **When** the user enters ordinary non-empty text (≤ 500 chars, not matching higher-priority rules).
* **Then**:
  * `turn_count` increments by `1`.
  * `score_delta` is `+1` (placeholder participation scoring; replaced by wit/provocation scoring in `SPEC-004`).
  * `category` is `"fallback"`.
  * `should_exit` is `False`.

### 4.3 Empty or Whitespace-Only Input
* **Given** an active session.
* **When** the user submits empty or whitespace-only text.
* **Then**:
  * `turn_count` increments by `1`.
  * `score_delta` is `0`.
  * `category` is `"empty"`.
  * Consecutive blank lines continue to trigger `"empty"` (never `"repeat"`).
  * `last_non_empty_input` is **not** overwritten by blank input.

### 4.4 Exceptionally Long Input (> 500 chars)
* **Given** an active session.
* **When** the user submits more than 500 characters (e.g., pasting a wall of text).
* **Then**:
  * `turn_count` increments by `1`.
  * `score_delta` is `0`.
  * `category` is `"long_input"`.
  * `last_non_empty_input` is **not** updated (preventing false repetition matches).
  * The computer mocks the user without echoing the pasted text.

### 4.5 Immediate Repetition
* **Given** the previous non-empty normalized input was `"whatever"`.
* **When** the user enters `"  WHATEVER  "` again on the next turn.
* **Then**:
  * `turn_count` increments by `1`.
  * `score_delta` is `0`.
  * `category` is `"repeat"`.

### 4.6 Explicit Exit-Help Request
* **Given** an active session in any state (including future fake PowerShell mode).
* **When** the user clearly asks how to leave (e.g., `"how do i exit"`, `"how do i quit"`, `"how do i get out"`, `"how do i leave"`).
* **Then**:
  * `turn_count` increments by `1`.
  * `score_delta` is `0`.
  * `category` is `"exit_help"`.
  * `should_exit` is `False`.
  * The computer immediately provides the real exit instructions (`really exit` or `Ctrl+C`) without trapping the user in the prank.

### 4.7 Standard Exit Attempt (`exit` / `quit`) & Discoverability
> From v0.3.0, [SPEC-003](./003-fake-powershell.md) decides what the 1st and 2nd attempts do. The 3rd still reveals `really exit`.

* **Given** an active session (and `SPEC-003` Fake PowerShell is not yet implemented).
* **When** the user enters `exit` or `quit` (normalized).
* **Then**:
  * `turn_count` increments by `1`.
  * `score_delta` is `0`.
  * `exit_attempts` increments by `1`.
  * `category` is `"exit_attempt"`.
  * `should_exit` is `False`.
  * **Discoverability:** On the **1st and 2nd** attempts, the computer refuses and mocks the user. On the **3rd+ attempt**, the computer exasperatedly reveals `really exit` (and `Ctrl+C`).

### 4.8 Real Exit Hatch (`really exit`)
* **Given** an active session in any state.
* **When** the user enters `really exit` (normalized).
* **Then**:
  * `turn_count` does **not** increment (the exit command itself is not counted as a conversational turn in the summary).
  * `score_delta` is `0`.
  * `category` is `"real_exit"`.
  * `should_exit` is `True`.
  * In normal mode, the CLI prints an in-character parting shot + session summary (`turns` and `score`) and exits with code `0`.
  * In **support mode** (Section 4.9), the CLI prints a calm, respectful goodbye (no mockery, no score jab) and exits with code `0`.

### 4.9 Distress / Self-Harm Override ("Drop the Act" & Sticky Support Mode)
* **Given** an active session.
* **When** the user's input matches high-confidence distress or self-harm phrases (e.g., `"i want to kill myself"`, `"i'm going to end my life"`, `"i want to die"`, `"suicidal"`, `"hurt myself"`). Comic hyperbole stays in the game: `"kill myself laughing"`, `"I want to die laughing"`, and `"I want to die of laughter"` (also `"of embarrassment"` or `"of boredom"`). Another real disclosure in that same line still opens support mode.
* **Then**:
  * `SessionState.in_support_mode` becomes `True`.
  * `category` is `"safety_support"`, `score_delta=0`, `turn_count` unchanged.
  * The computer immediately drops the hostile persona and prints a calm, respectful, out-of-character message offering real-world crisis resources (e.g., 988 in the US/Canada or local emergency/crisis support) and noting the user can type `really exit` or press `Ctrl+C` anytime—or type `resume` if they intentionally want to return to the game.
* **Subsequent turns while `in_support_mode` is `True`:**
  * `really exit` exits cleanly with a calm, non-hostile goodbye.
  * Typing `resume` (normalized) sets `in_support_mode = False` and returns gently to the game (`category="support_resume"`).
  * Any other input remains calm and supportive (`category="safety_support"`) and **never** snaps back into mockery.

### 4.10 Keyboard Interrupt (`Ctrl+C`) & EOF (`Ctrl+Z` / `Ctrl+D`)
* **`Ctrl+C` (`KeyboardInterrupt`):** Always acts as an **unconditional emergency exit**. The CLI catches `KeyboardInterrupt`, prints a brief clean parting line (calm if in support mode; no Python traceback), and exits with code `0`.
* **EOF (`EOFError`):** Exits cleanly with code `0` and a brief parting line (no Python traceback).

### 4.11 Shuffle-Bag Variety & Determinism
* **Per-category shuffle bag:** For any response category with 2+ lines, the engine draws from a seeded per-category shuffle bag and refills/reshuffles only when exhausted—preventing repeats within a full cycle and preventing an immediate repeat across the reshuffle boundary.
* **Reproducibility:** Given an identical `random.Random(seed)` instance and an identical sequence of user inputs, `Engine` produces the exact same sequence of `TurnResult` objects every time.

---

## 5. Lightweight Architecture & Contract

Keep dependencies minimal (Python standard library for runtime; `pytest` for tests) and decouple pure engine logic from terminal I/O:

```text
src/
  abuse/
    __init__.py
    __main__.py      # Entry point (`python -m abuse`)
    cli.py           # Terminal I/O loop (injectable stdin/stdout streams)
    engine.py        # SessionState, TurnResult, Engine.respond(text)
    responses.py     # Curated, safety-reviewed response banks
tests/
  test_spec_001_core_loop.py
  test_content_safety.py
pyproject.toml
```

### Structured Engine Contract
```python
@dataclass(frozen=True)
class TurnResult:
    message: str
    category: str
    score_delta: int = 0
    should_exit: bool = False
```

Tests assert on `TurnResult.category`, `score_delta`, `should_exit`, and `SessionState` fields—so we can sharpen or rewrite jokes in `responses.py` freely without breaking behavioral tests.

---

## 6. Safety & Constraints

* Every string in `responses.py` must comply with Section 2 of [development-plan.md](../development-plan.md).
* `tests/test_content_safety.py` runs in Slice 1 and validates:
  1. Zero prohibited slurs or identity-targeted terms across all response banks.
  2. Distress/self-harm inputs trigger `category="safety_support"`, set `in_support_mode=True`, stay supportive on subsequent turns, and exit calmly on `really exit`.
  3. Long pasted inputs (> 500 chars) are never echoed back.

---

## 7. Acceptance Criteria

### Technical
- [x] `python -m abuse` displays the banner, an opening jab, and the `> ` prompt without incrementing `turn_count`.
- [x] Rule precedence matches Section 3.2.
- [x] Ordinary input increments `turn_count` by 1, awards `score_delta=+1`, and returns `category="fallback"`.
- [x] Empty/whitespace input increments `turn_count`, awards `0` points, returns `category="empty"`, and consecutive blanks stay `"empty"` rather than `"repeat"`.
- [x] Input > 500 characters increments `turn_count`, awards `0` points, returns `category="long_input"`, does not echo the input, and does not overwrite `last_non_empty_input`.
- [x] Repeating the previous non-empty input (case/whitespace-insensitive) increments `turn_count`, awards `0` points, and returns `category="repeat"`.
- [x] Explicit exit-help requests immediately reveal `really exit` and `Ctrl+C` (`category="exit_help"`).
- [x] `exit` / `quit` increments `turn_count` and `exit_attempts`, awards `0` points, keeps the session running, and reveals `really exit` by the 3rd attempt.
- [x] `really exit` does not increment `turn_count`, returns `should_exit=True`, prints the parting shot + summary (or calm goodbye in support mode), and exits with code `0`.
- [x] Distress/self-harm phrases trigger sticky `in_support_mode=True` (`category="safety_support"`), stay supportive on follow-up turns, exit calmly on `really exit`, and only return to the game on explicit `resume`.
- [x] `Ctrl+C` and EOF exit cleanly with code `0` and no Python traceback.
- [x] Per-category shuffle-bag selection avoids repeats within a full pool cycle and across reshuffle boundaries.
- [x] Identical seed + identical input sequence produces identical `TurnResult` sequences.
- [x] `pytest` passes all `SPEC-001` and `test_content_safety.py` tests.

### Creative
- [ ] **The 20-Turn Test:** After twenty exchanges, does the player still want to know what the computer will say next?
