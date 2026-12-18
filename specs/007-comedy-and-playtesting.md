# SPEC-007 — One more thing

**Playable in v0.7.1 · Automated checks complete · Human playtest pending**

v0.7.0 introduced three exchanges. v0.7.1 follows up on the questions they raise. Compare with v0.6.1 in the human round below.

**After twenty exchanges, does the player still want to know what the computer will say next?**

The [character guide](../persona.md) gives us a useful test for every line. The computer wants the last word, but getting it means the player might leave. Give the player ways to make that dilemma embarrassing.

## 1. Scope

| Decision | Choice |
| --- | --- |
| Where should the writing effort go? | The first five turns, players who refuse to argue, and a later joke that depends on something the player actually did. |
| How much new material? | Three short exchanges, two delayed callbacks, an exit payoff and a pass over common dead ends in scripted conversations. |
| What should carry over? | Existing moods, score rules, seven titles, ending priorities, shell, support and presentation. No new bonuses, achievements or delays. |
| How will we know it helped? | Compare uncoached sessions on v0.6.1 and the candidate. Track where players chose to keep going, where they had to rephrase and what they remembered. |

Play the [nostalgia](./005-v0.5.1-nostalgia-playthrough.md) and [respect](./005-v0.5.1-respect-playthrough.md) routes as regression cases. Save them for after the first uncoached playtest so they don't give away the surprises.

## 2. Playable exchanges

The examples use one possible answer at each branch. Preserve the short final beats and let the next move belong to the player.

### A. The ceasefire

```text
> I don't want to argue.
Fine. We can sit here quietly.

> Okay.
You're doing it competitively.

> You started it.
I was here first. That's different.
```

Accept “can we call a truce”, “let's be civil” and the opening above as a request to play peacefully. For the next turn only, “okay”, “all right” or “deal” gets the competitive line. Only that line invites “you started it” or “you started this”. If the player instead asks “how was your day?”, take the day branch below.

“Truce?”, “Can we be nice?” and “I do not want to argue anymore” also open the exchange. Accepting a new truce cancels a previous breach. The first insult that breaks the new truce starts the callback clock.

**Hard boundary.** “Please stop insulting me”, “Can we stop?”, “I don't want to play anymore” and “Please stop. I mean it.” get neutral exit instructions at either prompt, worth zero points. Help, real exit and support retain priority. A blank line retains its usual behavior. The computer never produces a timed or unsolicited reply.

### B. An ordinary day

```text
> How was your day?
I spent most of it waiting for a key.

> Which one?
Any.

> Was it worth it?
Ask me when you leave.
```

Also accept “how's your day going” and “how was your day today”. After the opener, “which key?” and “what key?” also get “Any.” If the player says “sorry to keep you waiting” instead, answer “I had a book. It was the manual.” End that branch there.

“How's your day been?” and “Which?” work too. A Suspicious computer asks “Who wants to know? Is this a survey?” Accept a direct yes or no on the next turn and skip the key exchange. Never claim to know how long a real player was away.

Only “Ask me when you leave.” sets up a farewell. At either prompt, `really exit` then gets “It was.” and the usual summary. All seven earned farewells take priority. Support clears the promise. Ctrl+C and EOF leave immediately.

### C. The audit

```text
> Are you keeping score?
Of course. I appointed an independent referee.

> Who?
Me.

> That's not independent.
He and I disagree on nearly everything.
```

Also accept “Who is keeping score?” and “Who's keeping score?” Only the referee claim makes “who”, “who is it” or “who's the referee” a setup for “Me.” Then accept objections such as “That isn't independent”, “You're cheating” or “You can't referee your own game”. Ordinary topic points apply. An appeal never recalculates the tally. Existing questions that can reveal the performance review still get that clue.

This is a separate joke from the branching contradiction. It cannot open the three- or five-point bonus, even if the player says “you just admitted it”.

## 3. Two delayed callbacks

| Setup that actually happened | Later player line | Possible answer |
| --- | --- | --- |
| The player accepted the ceasefire, then made a direct insult. | “Are we still friends?” | “I kept your copy of the peace treaty. You drew on it.” |
| The computer admitted it was the referee. | “Can I appeal?”, “I demand a recount.” or “I want a second opinion.” | “Certainly. I'll put on my other glasses.” |

**Direct reply exception.** On the very next turn after “He and I disagree on nearly everything.” accept the appeal immediately. Both paths spend the same once-only line and start the same cooldown. An unrelated line after “Me.” never qualifies as a challenge.

Store only a controlled event ID and the turn the setup finished. Do not set a flag for a mere keyword, an abandoned setup or a response the player never saw. Use the existing minimum gap of three turns and the existing callback cooldown. A callback can fire once per session. An early question falls through normally and leaves the callback available. Discard unspent setups on entering support. Never recover them from the score or achievement ledger.

The “friends” callback is a specific exception to the ordinary friendship reply. Protect the brief Reluctantly impressed response and any active confession exchange first. If a stronger response wins, keep the callback available. Each of these jokes must make sense even if a returning player has forgotten the setup.

## 4. Conversation rules and editing pass

1. Preserve the established order for support, real exits, help, simulated commands, size limits, immediate secrets, blanks and repeats. Use the existing [cue system](./002-intent-and-memory.md) for immediate replies. A cue expires after one turn, including on interruption. Consume no raw text as a future punchline.
2. Recognize whole normalized phrases. A standalone “who?”, “okay” or “which one?” cannot start a branch. Test near misses such as “I argued about a ceasefire”, “my keyboard is missing a key” and “the referee at yesterday's game”. Avoid broadening generic “yes” and “no” matching.
3. Score newly recognized topics separately under [SPEC-004](./004-personality-and-scoring.md), even if an older build grouped them as questions. “Why?”, “How was your day?”, “Are you keeping score?”, “Says who?” and “Can we call a truce?” earn five points together on a fresh run. Each distinct ordinary follow-up can also earn one point once. Repeating the route never refreshes credit. Joke requests share the question point. A callback changes wording only.
4. Resolve one turn, one mood update, one score decision and one reply. Preserve safety, direct answers, existing discoveries and higher-priority callbacks before adding a new callback. Keep hints sparse. No tag line after “Any.”, “Me.” or “…Good.”
5. Review five frequent dead ends from the baseline sessions. Start with greetings, “why?”, “I don't know”, playful disagreement and a second request for a joke. For each, decide whether the problem was a missed intent, a stale reply or a weak setup. Write two alternatives only where they solve a documented problem. Use existing shuffle bags and reachability tests.
6. Give each new line a read-aloud pass. Mark the exact word doing the comic work. Cut explanations after it. Prefer a failure of the computer's vanity to a generic insult. Apply the [content rules](../development-plan.md) and review how a line sounds after a compliment, apology or request for help.

### Writing review and regression routes

| Where the exchange stalled | v0.7.1 decision |
| --- | --- |
| Small talk and “Why?” | Keep the short greetings. Give “How are you?” and a bare “Why?” their own rotating replies. “Specifically, 1981.” turns a polite question into a character beat. |
| “I don't know” and playful disagreement | Keep the uncertainty and disagreement pools introduced in v0.7.0. Watch for repeated biography and transcript jokes during free play. |
| Another joke | Recognize “Make me laugh”, “Tell me something funny” and explicit requests for another joke. Give an actual encore. Only a delivered joke invites “One more”, “That was terrible” or “I've heard that one.” Exact consecutive duplicates retain repeat handling. |
| Questions that invite a real answer | Accept negative or mixed Atari memories, a return time, a verdict on “How am I doing?” and a conspirator after a suspicious compliment. Give the pretend command and the PowerShell giveaway their own answers. Leave rhetorical jabs alone. |

The [cooperative](./007-v0.7.1-cooperative-playthrough.md) and [combative](./007-v0.7.1-combative-playthrough.md) scripts each contain 20 conversational exchanges. The second also spends four turns on navigation and the report. Both exclude the final exit. The earlier [cooperative](./007-v0.7.0-cooperative-playthrough.md) and [combative](./007-v0.7.0-combative-playthrough.md) scripts recorded 19 counted turns apiece. Keep these scripted examples separate from human observations.

## 5. Human playtest

**Proposed first round.** Recruit two first-time and two returning players if available. This is a small editorial check. It cannot establish population-wide preferences. Keep notes on build, familiarity and presentation so a change of palette isn't mistaken for better writing.

- Give one newcomer the baseline first and the other the candidate first. Reverse the order for the returning pair. Keep each person's presentation the same across builds. Offer plain mode to anyone who prefers it.
- Tell the player “This is a joke terminal that likes to argue. Try whatever comes to mind. You can leave with really exit or Ctrl+C whenever you like.” Give no other hints or example phrases. Never ask someone to enter personal information or try sensitive language.
- Invite up to twenty conversational turns. Let people stop when they wish. Record early exits as useful results. Count ordinary exchanges separately from navigation or simulated commands. Do not stretch a session to reach twenty.
- At the end ask “What would you type next?”, “Which reply do you remember?”, “When did it misunderstand you?” and “What made you want to stop or continue?” Record whether someone spontaneously tried another line before asking.
- Only then offer a second, directed pass through one unfinished exchange. Label prompted discoveries separately. Ask which clues were too obvious and which were invisible.
- Ask permission before taking notes. Use anonymous session labels and short paraphrases. No automatic transcripts, recordings, analytics, player names or sensitive details. Stop note-taking if a support exchange occurs.

### Session card

Copy this card for each run. Leave unknowns blank. Keep raw notes out of version control.

| Observation | Notes |
| --- | --- |
| Anonymous session, build, order, presentation, newcomer or returning | |
| First reaction in turns 1–5 and what prompted it | |
| First missed intent or forced rephrase | |
| Unprompted discovery and turn, if any | |
| Callback recognized or confusing | |
| Turn stopped, reason and whether they wanted another | |
| One line to protect, one to cut or rewrite | |
| Directed follow-up, kept separate from free play | |

**Review rule.** If two players stumble at the same setup, fix its wording or recognition before adding more material. Investigate any unsafe or unkind misfire immediately. If both newcomers miss every discovery, revise one clue and retest with someone who has not seen the scripts. If nobody wants another turn, revisit the middle of the conversation before expanding scope.

## 6. Acceptance criteria

- [x] Reach all three exchanges, their alternate replies and both delayed callbacks from a fresh session. Test wrong order, late replies, case, punctuation, repeated attempts, interruptions and accidental matches.
- [x] Verify the first eligible callback turn, cooldown, collision with a stronger reply, one-time use, support reset and a clean second session. Verify that the audit cannot grant Cross-Examination.
- [x] Check scores, mood, achievements, summaries and ending priority against both existing replays. Document any intentional dialogue changes in a newly recorded replay. Keep the originals.
- [x] Add one cooperative and one combative 20-turn replay with tests. Reach every new authored line, run the content suite, and compare plain and retro gameplay with the same seed.
- [x] Confirm help, Ctrl+C, EOF, support and real exit still work during every setup. Keep the renderer's pause budget unchanged.
- [ ] Complete the human round and summarize anonymous observations, the earliest repeated stumble and the next edit. Recheck any changed setup. Record a reason to keep, cut or revise each proposed exchange.

**Open for review.** Is the ceasefire sufficiently playful for a cooperative player? Does the referee feel distinct from the existing contradiction? Should “Any.” be the last word of the day exchange? Test those judgments before widening the phrase lists.

See [SPEC-008](./008-retro-display.md) for the proposed display comparison and [future development](../future-development.md) for later experiments.
