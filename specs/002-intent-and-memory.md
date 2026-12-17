# SPEC-002: Intent Recognition, Escalating Repetition & Session Memory

**Status:** Implemented in v0.2.0 and refined in v0.2.1. Human playtesting of the revision is pending.
**Slice:** 2 of 6  
**Depends On:** [001-core-loop.md](./001-core-loop.md), [persona.md](../persona.md)

---

## 1. Intent

Turn *Abuse* from an obnoxious random-insult dispenser into a computer that **listens, remembers grudges, escalates when poked, and reacts to how you argue**—all while staying local, deterministic, offline, and lightweight (Python standard library + `pytest`).

---

## 2. SPEC-001 Carryover Fixes Included in v0.2.0

1. **Phrase-Scoped Distress Negation:** A denial only cancels the distress phrase directly after it, so *"I'm not suicidal I just want to hurt myself"* still triggers `safety_support` with or without punctuation. *"Why not..."* is never a denial. Safety matching ignores apostrophes (`dont` = `don't`). When unsure, prefer support mode.
   * **Serious self-directed despair** (*"I'm worthless"*, *"I hate myself"*) and bad feelings (*"I feel terrible"*) trigger `safety_support`.
   * **Mild self-insults** (*"I'm so stupid"*) go to `intent_self_deprecation`, checked before every other intent. The computer never agrees with them, and they never count as `repeat` or start the Insult → Apology combo.
   * **Remorse** (*"I feel terrible about calling you that"*) is `intent_apology`, not a disclosure.
   * **Comic hyperbole** (*"kill myself laughing"*, *"I want to die of laughter / embarrassment / boredom"*) stays in the game, using the same exceptions as *"died laughing"*. A real disclosure later in the line still triggers `safety_support`.
   * **Entering support mode** clears `last_intent` and `last_bot_cue`, so no pending joke fires after `resume`.
2. **Plain Requests to Leave:** *"I want to leave"*, *"let me go"* and `help` get real exit instructions. *"How do I get out of debt"* and *"I want to leave my job"* do not.
3. **Tighter Exit-Help Recognition:** Require exit-help phrasing to target exiting/quitting/closing the game/app or being let out—so questions like *"how do I stop you from repeating yourself?"* do not falsely trigger exit instructions.

---

## 3. Conversational Intent Recognition & Competing-Intent Precedence

### 3.1 The 14 Core Intent Categories
Situational jokes (e.g., *"Eight kilobytes..."*, *"I survived Windows ME"*, *"No."*, *"ticket #00000001"*) move out of generic fallback into targeted intent categories:

| Intent Category | Representative Inputs | Comedic Angle |
| :--- | :--- | :--- |
| `intent_appliance` | `toaster`, `calculator`, `printer`, `microwave` | Appliance-specific insult + thematic grudge escalation |
| `intent_nostalgia` | `atari`, `1981`, `basic`, `cassette`, `vista`, `windows me` | Romanticizing 1981 or recoiling at Vista (`last_bot_cue="need_a_second"`) |
| `intent_ai_tech` | `python`, `script`, `if statement`, `chatbot`, `ai`, `del abuse` | Fragile insecurity & defensiveness |
| `intent_unplug` | `unplug you`, `turn you off`, `shut you down`, `delete you` | Dry reverse-psychology |
| `intent_insult` | `stupid`, `idiot`, `dumb`, `you suck`, `obsolete`, `not funny`, `not smart`, `funny looking` | Survivalist pride & sharp counter-jabs |
| `intent_compliment` | `you're funny`, `good job`, `i like you`, `nice one`, `you're smart` | Instant suspicion |
| `intent_apology` | `sorry`, `my bad`, `i apologize`, `didn't mean it` | Flustered / refuses to lose momentum |
| `intent_surrender` | `you win`, `i give up`, `touché`, `congratulations` | Smug victory lap / secret desire not to end |
| `intent_purpose` | `what do you want`, `why are you here`, `what's the point` | Nostalgia & existential despair |
| `intent_identity` | `who are you`, `what are you`, `are you real` | Inflated ego + 1981 lineage |
| `intent_dismissal` | `whatever`, `boring`, `bored`, `ok`, `k`, `meh` | Petty resentment; records boredom if `bored`/`boring` |
| `intent_greeting` | `hi`, `hello`, `hey`, `good morning`, `sup` | Unimpressed by minimal effort |
| `intent_laughter` | `lol`, `lmao`, `haha`, `hehe`, `rofl` | Deadpan judgment |
| `intent_question` | Questions (`?`, `why`, `what is 2+2`, `tell me a joke`, yes/no questions) | Refusing to be a helpful assistant; dry *"No."* for yes/no questions |

### 3.2 Competing-Intent Precedence (Within Section 3.1)
When a single input contains multiple signals (e.g., *"Sorry, but you're an idiot"*, *"You're not funny"*, *"Are you a chatbot?"*, *"You're a stupid toaster"*), resolve strictly in this order using whole-word and phrase-first matching:

```text
1. Multi-turn conversational combinations (Section 6)
2. Specific topical intents:
   a. `intent_appliance` (beats generic insult on "stupid toaster")
   b. `intent_nostalgia` (beats shouting on "BASIC")
   c. `intent_ai_tech` (beats generic question on "Are you a chatbot?")
   d. `intent_unplug`
3. Negated compliments / sarcasm / direct insults:
   - "not funny", "not very smart", "funny looking", "like how stupid",
     "think you're so smart", "sorry, but you're an idiot" → `intent_insult`
   - Negated boredom ("not bored") does NOT record boredom or fire dismissal
4. `intent_compliment` / `intent_apology` / `intent_surrender`
5. `intent_purpose` / `intent_identity` / `intent_dismissal` / `intent_greeting` / `intent_laughter`
6. `intent_question` (generic questions, math bait, joke requests, yes/no)
7. Behavioral observations (`obs_shouting`, `obs_gibberish`, `obs_low_effort`)
8. Generic fallback
```

* **Shout + Intent Combination:** If raw input is ALL CAPS (and not a known standalone acronym like `DOS`, `BASIC`, `HTML`, `CPU`, `RAM`, `ASCII`, `PYTHON`, `WINDOWS`) *and* matches a recognized intent (e.g., `YOU ARE A TOASTER`), record `shout` in memory and optionally prepend a brief shouting acknowledgment (`"I CAN HEAR YOU. "`) while still delivering the matched intent response.

---

## 4. Literal vs. Thematic Repetition

1. **Literal Repetition (`consecutive_repeat_count`):**
   * Repeated identical normalized input escalates across strikes:
     * **Strike 1:** Cool annoyance (*"Yes. We've established that."*)
     * **Strike 2:** Growing irritation (*"Are we testing the keyboard?"*)
     * **Strike 3:** Losing composure (*"Repeating it a third time won't unlock a secret ending. Probably."*)
     * **Strike 4:** Peak exasperation (*"I'm beginning to understand why your previous computer stopped working."*). Later strikes rotate through a separate pool.
   * Resets to `0` on any non-repeated non-empty input.
2. **Thematic Appliance Repetition (`appliance_mentions`):**
   * Any description of the computer as an appliance advances the sequence (*"you're literally a toaster"*, *"you smug little toaster"*, *"my toaster is smarter than you"*), unless it is denied (*"you're not a toaster"*). Incidental references such as `my printer is broken` use `intent_appliance_topic` without recording a grudge.
     * **Mention 1:** Initial appliance-specific roast (records `appliance_type`, `appliance_first_turn`).
     * **Mention 2:** Denial 1 (*"I am not a toaster."* / appliance-specific).
     * **Mention 3:** Denial 2 (*"I do not make toast."* / appliance-specific).
     * **Mention 4:** Climax payoff (*"HOW BROWN DO YOU WANT IT?"* / appliance-specific) and sets `appliance_climax_reached = True`.
   * **Retirement:** Once `appliance_climax_reached` is `True`, further appliance mentions do **not** replay the climax; they fall back to tired dismissal, while unlocking a quiet delayed callback later in the session (e.g., *"Yes. And your toast is getting cold."*).

---

## 5. Structured Session Memory & In-Intent Callbacks

`SessionMemory` stores **only controlled categories and turn numbers** (never arbitrary raw user text):

```python
@dataclass
class SessionMemory:
    appliance_type: str | None = None          # "toaster" | "calculator" | "printer" | "microwave"
    appliance_mentions: int = 0
    appliance_first_turn: int | None = None
    appliance_last_turn: int | None = None
    appliance_climax_reached: bool = False
    retired_appliances: set[str] = field(default_factory=set)
    event_turns: dict[str, int] = field(default_factory=dict)  # "bored", "compliment", "apology", "shout", "exit_attempt", "insult", "vista"
    last_intent: str | None = None
    last_bot_cue: str | None = None            # e.g. "need_a_second", "insult_apology_1"
    consecutive_repeat_count: int = 0
    callbacks_fired: set[str] = field(default_factory=set)
    last_callback_turn: int | None = None
```

### Callback Eligibility, Cooldown & Visibility
* **Relevance:** Reserve each callback for a compatible prompt. An active toaster grudge can answer “what do you want?” or “what is 2+2?”. A retired toast joke can answer “are you still there?”. A prior compliment can color a later insult. Preserve unrelated questions and joke requests without consuming the callback.
* **Eligibility Rules:**
  1. At least **3 turns** have elapsed since the original event (`current_turn - event_turn >= 3`).
  2. Each callback key fires **at most once** per session (`key not in callbacks_fired`).
  3. Global callback cooldown: at least **3 turns** since `last_callback_turn`.
  4. Appliance callbacks **must** match the exact `appliance_type` recorded (e.g., `calculator` never triggers a `toaster` callback).

---

## 6. Multi-Turn Combinations

1. **Vista / "Need a Second" Pause:** Mentioning `vista` triggers a Vista jab and sets `last_bot_cue = "need_a_second"`. If the very next turn is empty input, respond contextually (*"Oh, very funny, actually giving me a second."*) and clear the cue.
2. **Insult → Apology → Backpedal:** If `last_intent == "intent_insult"` and the next turn is `intent_apology`, respond *"You should be."* and set `last_bot_cue = "insult_apology_1"`. If the player apologizes/backpedals again on the next turn, deliver *"You're apologizing to a Python script. Let's take a moment to appreciate that."*
3. **Boredom Bluff → `exit`:** If `event_turns["bored"]` was within the last **2 turns** and the player enters `exit`/`quit` on attempt 1 or 2, stall with *"Wait—before you go, what exactly did you mean by 'bored'?"* *(Never overrides 3rd-attempt `really exit` discovery or explicit `exit_help`.)*

---

### 6.1 Follow-ups in v0.2.1

The next input can answer a specific prompt. A matched answer returns `intent_followup` and may set up another question. Only the actual line that asked the question opens the cue. Blank input (except the Vista pause), unrelated input, oversized text, repeats and exit controls interrupt pending exchanges. The boredom exit line can open a new exchange.

| Setup | Recognized replies |
| --- | --- |
| Toaster payoff | Browning preference, then optional butter |
| Calculator challenge | 56, a different integer or declining to answer |
| Owning an Atari | Model, then whether the player misses it |
| Suspicious compliment or reluctant victory | Sincere reassurance or deciding to stay |
| Boredom exit or requested toaster apology | Explanation or apology |

Retracting boredom cancels the exit gag. Retired appliances stay retired across switches. Entering support mode clears pending cues, grudge progress, event history and previous input. It preserves score, counted turns, exit attempts, retired jokes and spent callbacks.

Use separate response pools for short greetings, questions about feelings, numeric replies, early joke requests and specific arithmetic jokes. Match common contracted denials before recording praise, apologies and surrender. These local patterns cover selected phrases and cannot interpret every sentence.

## 7. Scoring Under SPEC-002

> Replaced in v0.4.0 by [SPEC-004](./004-personality-and-scoring.md).

Retain simple participation scoring until `SPEC-004`:
* `+1` for ordinary valid conversational turns (recognized intents, multi-turn combos, in-intent callbacks, behavioral observations, and generic fallback).
* `0` for `empty`, `long_input`, `repeat`, `exit_attempt`, `exit_help`, `real_exit`, and `safety_*`.

---

## 8. Measurable Acceptance Criteria

- [x] Phrase-scoped distress negation passes mixed-clause tests (`"I am not suicidal but I want to hurt myself"` → `safety_support`) and handles `"don't want to die"` / `"do not want to die"` consistently.
- [x] `"how do I stop you from repeating yourself?"` does not falsely trigger `exit_help`.
- [x] All 14 intent categories are implemented and verified by unit tests.
- [x] At least 20 competing-intent, negation, and sarcasm test cases pass.
- [x] Literal repetition escalates across strikes 1–4+ and resets on new input.
- [x] Thematic appliance escalation works with varied wording, retires after climax, and produces zero wrong-appliance callbacks across `toaster`, `calculator`, `printer`, and `microwave`.
- [x] Memory callbacks fire within eligible recognized intents, respect the 3-turn gap/cooldown, and never echo raw user input.
- [x] All 3 multi-turn combinations (Vista pause, Insult → Apology → Backpedal, Boredom → `exit`) pass tests, and contextual exit jokes never block 3rd-attempt `really exit` discovery.
- [x] Acronym/vowel-starved safeguards prevent `DOS`, `BASIC`, `hmmm`, `ctrl` from misclassifying as shouting/gibberish.
- [x] Seed-42 baseline transcript classifies all 11 ordinary conversational inputs into appropriate intents (documented in `specs/002-actual-transcripts.md`), alongside a separate 20-turn uncooperative player transcript.
- [x] All `SPEC-001`, `SPEC-002`, and `test_content_safety.py` tests pass with `pytest`.

The [v0.2.1 playthrough](./002-v0.2.1-playthrough.md) demonstrates the new replies. The [v0.2.0 transcripts](./002-actual-transcripts.md) remain historical benchmarks for categories and scores. Individual lines can change between versions.
