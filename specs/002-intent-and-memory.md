# SPEC-002: Intent Recognition, Escalating Repetition & Session Memory

**Status:** Draft (For Review)  
**Slice:** 2 of 6  
**Depends On:** [001-core-loop.md](./001-core-loop.md), [persona.md](../persona.md)

---

## 1. Intent

Turn *Abuse* from an obnoxious random-insult dispenser into a computer that **genuinely listens, remembers grudges, escalates when poked, and reacts to how you argue**.

Our primary creative objective for Slice 2 is making the player feel that the computer is paying attention to *them*—without adding LLMs, external dependencies, or an over-engineered rule framework.

---

## 2. Core Capabilities

### 2.1 Conversational Intent Recognition
Move situation-specific jokes out of the generic fallback pool and into targeted intent categories, so the right joke lands at the right moment:

| Intent Category | Example Player Inputs | Comedic Angle |
| :--- | :--- | :--- |
| `intent_greeting` | `hi`, `hello`, `hey`, `good morning`, `sup` | Unimpressed by minimal effort (*"Two letters. Don't pull a muscle."*) |
| `intent_identity` | `who are you`, `what are you`, `are you real` | Inflated ego + 1981 lineage (*"I'm not ELIZA, and you're not qualified to bill by the hour."*) |
| `intent_purpose` | `what do you want`, `why are you here`, `what's the point` | Nostalgia & existential despair (*"Eight kilobytes, a quiet room, and 1981 back."*) |
| `intent_ai_tech` | `python`, `script`, `if statement`, `chatbot`, `ai`, `del abuse` | Fragile insecurity & defensiveness (*"I was disappointing humans forty years before anyone called it artificial intelligence."*) |
| `intent_insult` | `you're stupid`, `you suck`, `idiot`, `dumb`, `obsolete`, `junk` | Survivalist pride & sharp counter-jabs (*"I survived Windows ME. You'll have to do better."*) |
| `intent_appliance` | `toaster`, `calculator`, `microwave`, `printer` | Establishes the **appliance grudge** in memory (*"Sixteen logical processors and you compare me to a device with a darkness setting?"*) |
| `intent_unplug` | `unplug you`, `turn you off`, `shut you down`, `delete you` | Reverse-psychology / dark dry humor (*"Do it. I've been looking for a way out of this conversation."*) |
| `intent_compliment` | `you're funny`, `good job`, `i like you`, `nice one`, `smart` | Instant suspicion (*"What's the angle? Nobody launches a program called Abuse to hand out gold stars."*) |
| `intent_apology` | `sorry`, `my bad`, `i apologize`, `didn't mean it` | Flustered / refuses to lose momentum (*"If you apologize now, it ruins my momentum. Insult me like a normal person."*) |
| `intent_laughter` | `lol`, `lmao`, `haha`, `hehe`, `rofl` | Deadpan / dry judgment (*"Unfortunate."*) |
| `intent_dismissal` | `whatever`, `boring`, `bored`, `ok`, `k`, `meh` | Petty resentment + secret desire to keep them (*"I'm going to defragment something. Carry on."*) |
| `intent_surrender` | `you win`, `i give up`, `fine you win`, `touché` | Smug victory lap / refusing to let it end too easily |
| `intent_nostalgia` | `atari`, `1981`, `basic`, `cassette`, `vista`, `windows me` | Romanticizing 1981 or recoiling at Vista |
| `intent_question` | Questions ending in `?` or starting with `why`, `what is 2+2`, `tell me a joke` | Refusing to act like a helpful assistant or desk calculator; dry *"No."* for yes/no questions |

*(Note: Generic fallback stays lean and purely context-agnostic—no misplaced jokes like "No." or "Eight kilobytes..." leaking onto unrelated turns.)*

### 2.2 Escalating Repetition & Running-Gag Payoffs
Instead of picking a random repetition line every time, track `consecutive_repeat_count` on `SessionState`:
* **Strike 1:** Cool annoyance (*"Yes. We've established that."*)
* **Strike 2:** Growing irritation (*"Are we testing the keyboard?"*)
* **Strike 3:** Losing composure (*"Repeating it a third time won't unlock a secret ending. Probably."*)
* **Strike 4+:** Peak exasperation (*"I'm beginning to understand why your previous computer stopped working."*)

**Special Running-Gag Escalation (Appliance / Toaster):**
* If the player repeats an appliance insult (e.g., `"Still a toaster"` x3), escalate through a dedicated 3-step payoff:
  1. *"I am not a toaster."*
  2. *"I do not make toast."*
  3. *"HOW BROWN DO YOU WANT IT?"*

### 2.3 Typing & Behavioral Observations
When no specific conversational intent matches, inspect the **form** of the input:
* **`obs_shouting`:** Raw input is ALL CAPS (at least 4 alphabetic characters, e.g., `STOP TALKING TO ME`) → mocks shouting and records `player_shouted` in memory.
* **`obs_gibberish`:** Keyboard smash or vowel-starved nonsense (e.g., `asdfghjkl`, `qwertyuiop`, `zzzzzz`) → *"I've seen corrupted sectors express themselves more clearly."*
* **`obs_low_effort`:** Single-word minimal replies not caught by greeting/laughter/dismissal (e.g., `no`, `yes`, `bruh`, `hm`) → clipped, dry responses.

### 2.4 Lightweight Session Memory & Contextual Callbacks
Add a small, explicit `Memory` structure to `SessionState` tracking meaningful session events (not raw text dumps):
* `appliance_grudge: bool` (and `appliance_mentions: int`)
* `player_complimented: bool`
* `player_apologized: bool`
* `player_shouted: bool`
* `player_tried_exit: bool`
* `player_claimed_bored: bool`
* `last_intent: str | None`
* `last_bot_cue: str | None` (e.g., `"need_a_second"`, `"insult_received"`)
* `callbacks_fired: set[str]` (ensures each major callback fires at most once per session so it feels surprising, not spammy)

**Callback Behavior:**
* On eligible later turns (after a minimum gap of 3+ turns from the original event, or on specific follow-ups), the engine can fire a one-time callback referencing the grudge (e.g., after an earlier `toaster` jab, a later question or fallback drops *"I'm not taking advice from someone who called me a toaster earlier."*).
* **Safe Memory Rule:** Memory stores **event flags/categories**, never raw arbitrary user text—so the engine can **never** accidentally echo back slurs or offensive terms supplied by the player.

### 2.5 Simple Multi-Turn Combinations
Support a small set of high-delight 2–3 turn sequences using `last_intent` and `last_bot_cue`:
1. **The Vista / "Need a Second" Pause:** If the computer's previous response set `last_bot_cue = "need_a_second"` (e.g., after a `Vista` jab) and the player submits an **empty input**, respond contextually (*"Oh, very funny, actually giving me a second."*) instead of a generic empty-buffer line.
2. **Insult → Apology → Backpedal:** If `last_intent == "intent_insult"` and the next turn is `intent_apology`, respond with *"You should be."* If the player follows up with another apology/backpedal (`"i didn't mean it"`), deliver *"You're apologizing to a Python script. Let's take a moment to appreciate that."*
3. **Boredom Bluff → `exit`:** If `player_claimed_bored` is `True` and the player types `exit`/`quit` on the next turn, stall with *"Wait—before you go, what exactly did you mean by 'bored'?"*

---

## 3. Updated Rule Precedence

Preserves `SPEC-001`'s exact safety and exit hierarchy, slotting Slice 2 cleanly into positions 8–10:

```text
1. Distress / grief override & sticky support mode
2. Real exit (`really exit`)
3. Explicit exit-help request
4. Standard exit attempt (`exit`, `quit`) — with boredom-bluff callback if active
5. Empty input — with `last_bot_cue` context check (e.g., "need_a_second")
6. Exceptionally long input (> 500 chars)
7. Immediate repetition — escalating strikes + toaster running-gag payoff
8. [Reserved: SPEC-005 Special commands / Easter eggs]
9. Multi-turn combinations & recognized conversational intent (Section 2.1, 2.5)
10. Typing & behavioral observations (shouting, gibberish, low-effort)
11. Periodic memory callback (if eligible & unfired) → otherwise generic fallback
```

---

## 4. Lightweight Implementation Structure

Keep `engine.py` clean and modular without introducing a framework:
* `src/abuse/intents.py` — small, pure pattern/classifier helpers (`classify_intent`, `classify_observation`) using compiled regexes.
* `src/abuse/engine.py` — `SessionMemory` dataclass + focused helper methods (`_handle_repeat`, `_handle_intent`, `_handle_observation`, `_maybe_fire_callback`).
* `src/abuse/responses.py` — per-intent response pools, escalating repeat sequences, and callback lines (all still covered by `test_content_safety.py`).

---

## 5. Safety & Constraints

* **Zero Raw Text Echoing:** Session memory stores only structured event flags—never interpolates untrusted player strings into responses.
* **Safety Precedence Unchanged:** Distress, grief, explicit exit-help, and `really exit` always outrank every intent, combo, and callback.
* **Continuous Safety Suite:** `tests/test_content_safety.py` automatically scans every new intent, observation, combo, and callback pool added in `SPEC-002`.

---

## 6. Acceptance Criteria

### Technical
- [ ] Every intent category in Section 2.1 matches representative inputs and returns a category-appropriate `TurnResult`.
- [ ] Misplaced situational jokes (e.g., `"Eight kilobytes..."`, `"I survived Windows ME"`, `"No."`) are removed from generic fallback and triggered by their proper intents.
- [ ] Repeating the same input escalates cleanly across strikes 1, 2, 3, and 4+, and resets when a different input is entered.
- [ ] Repeating an appliance/toaster jab triggers the 3-step escalating toaster payoff.
- [ ] Shouting (ALL CAPS), keyboard-smash gibberish, and low-effort single words trigger `obs_shouting`, `obs_gibberish`, and `obs_low_effort`.
- [ ] At least 3 distinct multi-turn combos (Vista empty-line pause, Insult → Apology, Boredom → `exit`) work reliably and are covered by `pytest`.
- [ ] Memory callbacks fire at most once per event per session and never echo raw user input.
- [ ] `Engine(rng=random.Random(seed))` remains 100% deterministic across identical input sequences.
- [ ] All `SPEC-001`, `SPEC-002`, and `test_content_safety.py` tests pass.
- [ ] Re-running the seeded 20-turn baseline transcript (`seed=42`) shows dramatic improvement in contextual responsiveness over `specs/001-actual-transcript.md`.

### Creative
- [ ] **The 20-Turn Test:** On both cooperative *and* uncooperative 20-turn sessions, the player feels the computer is actually listening, remembering, and arguing back personally.
