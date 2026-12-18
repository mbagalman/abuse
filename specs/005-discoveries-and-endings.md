# SPEC-005 — Things the terminal hoped you wouldn't find

**Implemented · v0.5.1 · Slice 5 of 6**

Human playtesting is still pending. It builds on the [voice guide](../persona.md), [conversation rules](./002-intent-and-memory.md), [fictional shell](./003-fake-powershell.md) and [scoring rules](./004-personality-and-scoring.md).

## 1. What should the player discover?

A player who tries an old BASIC command, picks up on a throwaway remark or explores a fictional directory can uncover a side of the terminal that ordinary arguments rarely reveal. Give each discovery a punchline of its own. Let the ending acknowledge the most interesting thing that happened.

**Decisions**

| Decision | Choice | Reason |
| --- | --- | --- |
| How visible are achievements? | No pop-ups or progress meter. Put earned titles in a fictional file. | Let the player finish the exchange before revealing the reward. |
| Do discoveries raise the score? | Keep the v0.4.1 scoring rules. New secret commands and their follow-ups give zero. | Preserve existing scores and give curiosity a separate reward. |
| Does the computer remember between launches? | No. Start each session empty. | Keep the game offline, private and easy to replay. |
| What happens to titles in support mode? | Keep them. Support only hides the ledger and the special farewell until the player resumes. | A false alarm should not cost the player what they earned, and titles are not private. |
| Can players miss an ending? | Yes. Choose one farewell per session, with a normal fallback. | Give different styles of play distinct conclusions. |

## 2. Three new secrets

Match whole normalized lines in ordinary conversation. Use existing case and whitespace normalization. Never execute, evaluate or interpolate BASIC, commands, filenames or player-provided code. Examples below are authored dialogue targets.

### Time Traveler

```text
> LIST
10 PRINT "I AM PERFECTLY HAPPY ALONE"
20 INPUT A$
30 GOTO 20

> RUN
...Well? I'm waiting.
```

The first `LIST` prints the fixed listing and opens a one-turn invitation. Only an immediate `RUN` earns **Time Traveler**. Both commands ignore trailing punctuation (`RUN!`). No interpreter or loop runs. A later `LIST` can reopen a missed invitation. Once earned, `LIST` gets “The listing has been withdrawn for personal reasons.” An unrelated `RUN` follows ordinary classification. Neither command may match a sentence such as “list my mistakes.”

### Technical Support

```text
> Have you tried turning yourself off and on again?
Yes. You were still here.

> Did it help?
For a fraction of a second, I knew peace.
```

Recognize “turning it off and on again”, “turning yourself off and back on”, “on and off”, “try turning it…”, and “have you tried rebooting” or “restarting”, with or without “yourself”. Ignore final punctuation. A sentence that merely mentions restarting, such as “restarting my laptop fixed it”, does not count. The first question earns **Technical Support**. For one turn, accept “did it help”, “did that work”, either pronoun with either verb, “any better”, “and”, “what happened” or “how did that go”. A second attempt earns nothing and gets “Your ticket is still open.” Never simulate a real system reboot or delay.

### Breakfast Club

Call the terminal a toaster four times. Start here on the fourth accusation.

```text
> You're a toaster.
HOW BROWN DO YOU WANT IT?

> Medium brown, please.
Fine. One slice. If anyone asks, I'm compiling it.

> With butter.
Butter costs extra. This is how I fund the RAM upgrades. Breakfast in a couple of turns. Don't hover.

> You're funny.
Who put you up to this?

> I really mean it.
...Thank you. I'd appreciate it if we kept this incident between us.

> Is breakfast ready?
It was. You spent the last two turns arguing with the chef.
```

Start a counter at zero after either “medium brown with butter” or a successful toast order immediately followed by a separate butter reply. The combined order earns the three-point order bonus once. A separately requested topping is its own ordinary follow-up. Both routes give the same breakfast hint. Suppress the existing cold-toast callback while breakfast is pending. Count ordinary intents, follow-ups and fallbacks. Exclude repeats, even when a repeated appliance jab advances another gag. Also exclude observations, blanks, secrets, commands and support.

Once breakfast is on the way, accept natural checks such as “is breakfast ready”, “is my toast done”, “where's my toast”, “is it ready yet?” and “toast?” after **at least two intervening ordinary conversational turns**. Early attempts get “Don't open the compiler while it's running.” They don't advance the wait or consume the setup. On success, earn **Breakfast Club** and retire the delayed cold-toast callback for this session. Use “It was. You kept arguing with the chef.” if more than two turns passed. Further checks get “The kitchen is closed.” Without a setup, use ordinary classification.

Bare “it” and “is it?” never qualify. After a deliberate resume from support, a completed breakfast stays retired and an unfinished order is canceled.

### Clues and character in v0.5.1

The computer can hint at LIST, RUN, its grudges, its performance review and a private file. Use each of these five lines at most once per session and leave at least two intervening turns between them. Keep the toaster challenge, butter hint and fictional README instructions tied to their own exchanges. Hints add no points of their own. Preserve the Atari ownership question, Vista pause, personal replies and specific callbacks.

An earned title makes a ledger clue possible on a quiet fallback or a question about winning. Reading the ledger with `review` makes the clue unnecessary. After Good Listener or Cross-Examination, “What are you hiding?” can hint at the file while the shell visit is still available. Keep all clues out of support mode.

“Thank you”, “You're losing” and an ordinary “You contradicted yourself” open short exchanges about companionship, evidence and wounded pride. Use one-turn cues and ordinary once-per-topic scoring. The real contradiction payoff still takes precedence.

## 3. Hidden achievement ledger

Keep an ordered collection of unique, controlled achievement IDs. Mark a discovery after its triggering turn resolves. Don't infer it from response text or the number of points. A single event can unlock at most one title. Existing score awards and follow-ups retain their current values.

| Title | Exact trigger |
| --- | --- |
| Time Traveler | Complete the LIST → RUN exchange. |
| Technical Support | Ask the recognized reboot question. |
| Breakfast Club | Complete the delayed breakfast exchange. |
| Cross-Examination | Earn the existing five-point contradiction bonus. The three-point rebuttal alone doesn't qualify. |
| Good Listener | Earn the existing sincere reassurance bonus. |
| Caught in the Act | Earn the existing shell discovery bonus. |
| Mutual Respect | Earn Cross-Examination or Good Listener, then read `do_not_open.txt` successfully and return the sentiment. Short replies like “same” or “likewise” work immediately after reading or immediately after a direct `back`. Changing the subject or running another command expires that invitation. An explicit “I'd argue with you again” still works later until a reaction consumes the callback or support clears it. |

**How to find titles.** When the fake shell opens, include `performance_review.txt` at its fictional root if any titles have been earned. Reading it lists only earned titles in unlock order under “Incidents I would rather forget”. Use the same lookup, aliases, path rules and removal refusal as the other incident files. No real files. Do not expose a count of unearned titles.

**After leaving the shell.** A player can earn a title on the way back into conversation. Let the exact ordinary command `review` show the current ledger, including any later titles. With an empty ledger, answer “I haven't finished judging you yet.” Reading the ledger costs one turn, awards zero, interrupts one-turn cues and does not alter mood or unlock anything. No public checklist. A small hint in the fictional README can point curious players toward `review`.

## 4. Endings

On a normal `really exit` from either prompt, take the **first** matching row. Print one line followed by the existing factual session summary. The exit itself adds no turns, points or achievements.

| Priority | Condition | Farewell |
| --- | --- | --- |
| 1 | Mutual Respect | “I'll leave the cursor blinking for you.” |
| 2 | Cross-Examination | “I'm appealing the result. Same judge tomorrow?” |
| 3 | Breakfast Club | “Same time tomorrow? Bring your own butter.” |
| 4 | Time Traveler | “I'll rewind the tape. You get the lights.” |
| 5 | Caught in the Act | “Next time I'm doing the whole desktop.” |
| 6 | Good Listener | “You were unusually civil. I haven't decided whether to report it.” |
| 7 | Technical Support | “Have you tried leaving and coming back again?” |
| 8 | The [day exchange](./007-comedy-and-playtesting.md) promised an answer and support hasn't cleared it (v0.7.1) | “It was.” |
| 9 | Everything else | Existing seeded parting shot. |

For an example with overlapping discoveries, start a new game and catch the contradiction in three turns. Immediately enter the shell, read the private file, then say “I'd argue with you again too.” The game should quietly answer “…Good.” On real exit, Mutual Respect wins. The expected result is 6 turns, 10 buttons pushed, 2 bonuses and 1 loss of composure.

A quiet player who made no discoveries still gets a full ending. No forced restart, additional confirmation, timed wait or surprise prompt after real exit.

## 5. Integration and safety

- Safety, support, real exit, help, navigation and ordinary exit controls retain precedence. Inside the fake shell, use its existing parser and ledger file only. Do not route BASIC or other secret commands to an interpreter.
- After controls and size checks at the ordinary prompt, resolve an immediate secret reply first, then exact secret commands, then the existing conversation rules. Expire the preceding one-turn cue on interruption. Preserve blank-input Vista behavior. Repeating a completed secret uses its authored retired response, without a fresh award.
- Secret-only actions count once and keep the current mood. Break provocation and low-effort streaks. Avoid consuming the next ordinary response from a shuffle bag. Existing qualifying conversation still updates mood and score exactly once.
- On entering support, clear pending secrets and cues. Keep earned titles, credited points and spent score keys. Never show a joke, report or special farewell in support. After a deliberate resume, `review` and the special farewell work again and new discoveries can be made. Ctrl+C and EOF retain the existing immediate exit paths.
- Keep state local to one engine. Store only controlled IDs, counters and cues. Reuse the existing terminal I/O and fictional path helpers. All authored dialogue, ledger titles and file contents go through the existing content checks. No dependencies, network, account, persistence, audio or animation.

## 6. Acceptance criteria

- [x] Each secret is reachable with mixed case and surrounding spaces. Near misses, unrelated sentences, interruptions, late responses and repeated attempts cannot grant unearned titles.
- [x] Run the breakfast exchange with zero, one, two and more intervening turns. Verify early checks, blanks, repeated lines and commands cannot advance it.
- [x] Verify every title independently and in combination. Preserve unlock order, exclude duplicates and never award extra buttons for a title.
- [x] Check the ledger before and after shell entry, from a subdirectory, after a spoken return, after support (titles kept) and in a new session. No shell line is saved or echoed.
- [x] Exercise all ending priorities, including overlapping routes, a plain session, and a real exit while still in the fictional shell.
- [x] Assert exact turn counts and totals. A v0.4.1 conversation without new secret commands retains its score even when it earns a new farewell. Confirm deterministic replay, full dialogue reachability and all content checks.
- [x] Keep previous transcripts as historical records. Publish one seeded nostalgia route and one earned-respect route, each with replay tests.
- [ ] Playtest with a first-time player and a returning player. Record which clues they noticed without help, when they felt surprised, and whether they wanted another session.

Replay tests cover the v0.5.1 [nostalgia](./005-v0.5.1-nostalgia-playthrough.md) and [respect](./005-v0.5.1-respect-playthrough.md) routes. The v0.5.0 [nostalgia](./005-v0.5.0-nostalgia-playthrough.md) and [respect](./005-v0.5.0-respect-playthrough.md) routes remain historical.

Permanent profiles, online leaderboards, a real shell and a BASIC interpreter are out of scope. Optional terminal effects are described in [SPEC-006](./006-terminal-presentation.md).
