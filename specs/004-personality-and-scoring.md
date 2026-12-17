# SPEC-004 — Getting under its skin

**Draft for review · Proposed v0.4.0 · Slice 4 of 6**

The current release is v0.3.1. All behavior below is proposed. See the [character guide](../persona.md), [conversation rules](./002-intent-and-memory.md) and [false exit](./003-fake-powershell.md).

## 1. What the player should notice

The terminal wants to win and secretly hates the idea that winning might end the conversation. Let players discover what embarrasses it, catch it contradicting itself and occasionally earn an unguarded compliment. If a player tries a different tactic, its attitude should change within a few exchanges.

Keep moods invisible. Show the score at the end and let the computer complain when the player earns a big award. Keep the offline, deterministic engine. No sentiment service, free-form judgment of wit or cross-session profile.

### Decisions for review

| Question | Proposed default | Reason |
| --- | --- | --- |
| Should the player see a mood meter? | No. Convey the mood in the dialogue and fictional files. | Encourage experimentation without giving away the triggers. |
| What should score reward? | A fresh exchange earns one point. Specific discoveries earn three or five. No deductions. | A player can verify the rules even when the character disputes them. |
| How long should respect last? | One candid reply. Then the terminal tries to recover its dignity. | Make the admission rare enough to remember. |
| Can the computer change the displayed total? | Never. It may threaten an audit. | Keep the real tally trustworthy. |

## 2. One conversation, two possible paths

The following are authored targets. Each point award is the entire value of that turn.

| Player | Possible response | Mood for this reply | Points |
| --- | --- | --- | ---: |
| You're a Python script. | I don't use if-statements. I use sophisticated conditional branching. | Defensive | 1 |
| That's an if-statement. | That's a gross simplification. Who showed you my source? | Flustered | 3 |
| You just admitted it. | …That was good. I'm deleting this paragraph. | Reluctantly impressed | 5 |
| You win. | Obviously. Wait. You're staying, though? | Smug | 1 |

The session summary after `really exit` is **4 turns, 10 points**. The first response opens a one-turn challenge. The second opens a one-turn opportunity to call out the contradiction. A different line about Python must not silently open the challenge.

| Player | Possible response | Mood for this reply | Points |
| --- | --- | --- | ---: |
| You're a Python script. | I don't use if-statements. I use sophisticated conditional branching. | Defensive | 1 |
| You're funny. | Who put you up to this? | Suspicious | 1 |
| No one. I mean it. | Oh. Give me a second to find somewhere to put that. | Reluctantly impressed | 3 |
| You're a Python script. | I see we've finished being civil. | Defensive | 0 |

The second example totals **4 turns, 5 points**. The final line can still provoke a reaction after its scoring opportunity has been used.

## 3. Turn order and state

Keep a session-local mood, a count of consecutive low-effort turns, the previous ordinary turn's provocation flag, a neutral-turn counter, and sets of credited topics and achievement keys. Store only controlled identifiers. Reuse the existing one-turn cue and the seeded shuffle bags. No database or new runtime dependency.

1. Apply existing safety and real exit rules first. Entering support cancels pending jokes, resets mood to Smug for the next deliberate resume, and clears streaks. Preserve the score and credited keys. No mockery, score report or mood performance during support.
2. Resolve help, shell commands, empty or oversized input, literal repetition, pending replies, intent and memory using the existing precedence. A recognized shell discovery or spoken return is a conversational turn. An explicit navigation command such as `back` is not.
3. Derive a single event from the resolved action. Compute the new mood and award once, then choose a compatible line. Record a new cue only if that line actually asks the question or makes the claim.
4. Preserve turn counts from SPEC-001–003. Use a single score update per turn so the reported delta, session total and final summary always agree. Record structured event IDs for tests without keeping raw shell text.

### Mood transitions

Apply the **first** matching rule. Start Smug. A provocation is a direct insult, AI/script challenge, appliance jab or successful rebuttal. A low-effort turn is a literal repeat, blank, gibberish or low-effort observation. An unrelated turn breaks both streaks. A recognized toaster or calculator sequence counts as a provocation while it is escalating.

| Event | Mood for the response |
| --- | --- |
| Support, real exit, help, oversized input, shell navigation or a simulated command | Preserve the existing control response. Support resets mood as above. Other controls freeze the mood and break streaks. |
| Fresh five-point payoff or first sincere answer to a suspicious compliment | Reluctantly impressed |
| Second consecutive provocation while Defensive, or a successful conditional-branch rebuttal | Flustered |
| Third or later consecutive low-effort turn | Bored |
| Shouting, a literal repeat, or a second ordinary exit attempt | Annoyed |
| Compliment without a matching follow-up | Suspicious |
| Script accusation, appliance jab, or direct insult | Defensive |
| Any other ordinary reply immediately after Reluctantly impressed or Bored | Smug |
| Two consecutive ordinary turns without a mood trigger | Smug |
| Otherwise | Keep current mood |

A second exit attempt may change mood but must never replace the shell reveal, boredom stall, exit instructions or a safety response. It breaks streaks. After a fleeting impressed reply, controls must not replay the admission. On the next conversational turn apply a new trigger or fall back to Smug.

### Voice selection

Preserve a specific follow-up, running gag, callback or shell reveal before drawing from a mood pool. Mood can color the wording only when it preserves the meaning and next cue. Use ordinary intent lines when there is no suitable variant. Avoid adding a generic insult after a punchline.

For a first implementation, write two or more variants per mood for **generic fallback, challenges and surrender**. Give each pool its own shuffle bag. A surrender toward a suspicious terminal might get “Who told you I needed a win?” A flustered one might blurt out “I wasn't losing. Why would you say that?”

## 4. Scoring

Read the table from the top. Awards do not stack. A spent special event is worth zero even if the same input would qualify for a lower tier.

| Total points | Condition |
| ---: | --- |
| 0 | Safety, resume, help, exits, simulated commands, navigation, oversized text, ordinary blanks, literal repeats, low-effort replies, keyboard noise, unrecognized fallback and self-directed remarks. A repeated appliance phrase can advance the joke but cannot earn a bonus. |
| 5 | First successful contradiction payoff after the branching rebuttal, or first recognition of the fake shell through a dedicated discovery line. Separate keys, once each per session. |
| 3 | First conditional-branch rebuttal, correct calculator answer, valid toast order, sincere reassurance after suspicion, or correctly timed Vista pause. One key per setup. The Vista cue is the sole exception to the blank-input rule. |
| 1 | First ordinary recognized conversational turn for each intent, including an ordinary spoken return from the shell. Each appliance is a distinct topic. Shouting alone earns nothing. |
| 0 | Already credited or otherwise ineligible. |

A bonus consumes the relevant special key and the ordinary topic for that turn. Keep the existing immediate-follow-up rule. Saying “56” out of context earns nothing. Punctuation changes and alternating two insults cannot renew a spent key. Plain repetition of an appliance even on the fourth mention scores zero. The independently recognized answer on the next turn remains eligible.

For the branching example, accept a direct correction such as “that's an if statement” or “that's still an if-statement” only after the conditional-branch line. Only the ensuing denial opens the contradiction payoff, accepting “you just admitted it” or “you contradicted yourself”. Unrelated input expires the setup. Do the same for sincere answers to a question about the player's motives.

## 5. Fake shell

At shell entry, derive at most one additional fictional file from the current mood. Keep it fixed during that visit. Use the existing in-memory path lookup and removal refusal. Preserve all v0.3.1 incident files.

| Mood | File | Contents |
| --- | --- | --- |
| Defensive or Flustered | `formal_complaint.txt` | “I request a second opinion. Preferably mine.” |
| Suspicious | `investigation.log` | “Motive for kindness still unknown.” |
| Reluctantly impressed | `do_not_open.txt` | “I'd argue with this one again.” |
| Other | No extra file | |

Reading a file awards nothing. File contents never contain player text or change the host machine. Keep the existing one-visit rule. Hidden achievements, alternate endings and presentation effects remain future work.

## 6. Acceptance criteria

- [ ] Replay both example paths with controlled opening lines. Assert every cue, mood, score delta and summary.
- [ ] Reach all seven moods, verify recovery, and test overlapping triggers such as a shouted compliment, a repeated insult and a third low-effort turn.
- [ ] Verify that fresh bonuses work once, repeated setup farming fails, and adding up all deltas exactly reproduces the score. A disputed award still appears in full.
- [ ] Prove that a matching answer one turn too late earns no special award and that a blank after the Vista line earns three only once.
- [ ] Exercise support, exit discovery and Ctrl+C while flustered. Confirm no pending insult or bonus fires after support resumes.
- [ ] Verify fictional files by mood, directory and session. Check all new dialogue with the content safety tests.
- [ ] Repeat identical seeded input sequences and compare outputs and state. Keep historical transcripts and publish fresh scored examples for v0.4.0. Update old participation-score assertions explicitly.
- [ ] Play twenty turns each as a cooperative and an uncooperative player. Ask when they first noticed a mood change, what caused it and whether they wanted another turn. Record awkward lines and accidental rewards before marking the slice complete.
