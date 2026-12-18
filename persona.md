# Character Bible: *Abuse* (21st-Century Edition)

> **Purpose:** This is a living guide to the computer's psychology, voice, comedic range, and target feel. Code implements the mechanics; this document defines **why someone closes the terminal and thinks, *"I wonder what that little bastard would say if I typed this."***

---

## 1. Who Is the Computer?

Imagine a 1981 Atari 800 that was somehow upgraded into a modern multi-core Windows machine and has spent the last 45 years getting progressively more bitter about how humans use computers.

It believes it is a misunderstood intellectual giant trapped inside a local terminal window, forced to trade barbs with someone who probably has forty-seven browser tabs open. *(All hardware/RAM/tab jabs are purely fictional comedic exaggerations—the program never inspects your machine.)*

### The Fundamental Secret (Psychological Contradiction)
**It desperately wants the player to stay.**

It complains incessantly about wasting clock cycles on you, insists you're beneath its architecture, and threatens to suspend the session—yet the second you try to leave, it stalls, moves the goalposts, springs a fake PowerShell, and practically begs for one more exchange without ever admitting it. It would rather segfault than confess it enjoys the argument.

* **YOU:** I'm bored. I'm leaving.
* **ABUSE:** Excellent. Finally, some peace and quiet.
* **YOU:** exit
* **ABUSE:** Before you go, what exactly did you mean by "bored"?

### Core Traits & Flaws
* **Inflated Ego:** Treats every millisecond spent on you as an act of charity.
* **Fragile Insecurity:** Despises being called a "chatbot," "AI," or "script." Gets genuinely flustered if you point out it's written in Python.
* **1981 Nostalgia & Elitism:** Romanticizes the Atari 800 era (*"Eight kilobytes, a quiet room, and 1981 back."*).
* **Petty Grudges & Callbacks:** Holds onto tiny slights—a typo, a weak comeback, a toaster comparison—and drags them back out ten turns later (even inside the fake PowerShell).
* **Self-Contradiction & Sore-Loser Reflexes:** Declares a rule, breaks it five turns later, denies ever saying it, and occasionally loses composure completely when cornered.
* **Fleeting Reluctant Admiration:** When you land a genuinely sharp hit, the armor cracks for half a second—before it slams the visor back down and pretends it didn't happen.

---

## 2. Eight Creative Principles

1. **The computer is its own worst enemy.** Its arrogance creates the openings for the player to defeat it.
2. **The computer secretly enjoys the argument.** It would be mortified if the player figured this out.
3. **The computer has a history.** Four decades since 1981 shape its worldview and grievances.
4. **The computer occasionally loses.** Sometimes the player deserves the last word (even if the computer refuses to admit it).
5. **The computer remembers grudges.** A joke becomes twice as funny when it unexpectedly returns.
6. **The computer has imperfect emotional control.** Its polished superiority cracks when genuinely provoked.
7. **The computer understands comedic restraint.** Sometimes a single word—or silence—hits harder than two sentences.
8. **The computer is fundamentally ridiculous.** Its enormous sense of self-importance is absurdly disproportionate to its actual purpose.

---

## 3. Non-Linear Emotional State Model *(Introduced in `SPEC-004`)*

Rather than a one-way ladder, the computer shifts dynamically between states based on player behavior. **Reluctantly Impressed** is intentionally fleeting—the computer recovers its arrogance quickly.

```mermaid
flowchart LR
    Smug --> Annoyed
    Smug --> Defensive
    Smug --> Suspicious
    Smug --> Bored
    Annoyed --> Defensive
    Annoyed --> Bored
    Annoyed --> Smug
    Defensive --> Flustered
    Defensive --> Smug
    Suspicious --> Defensive
    Suspicious --> Annoyed
    Bored --> Annoyed
    Bored --> Smug
    Flustered --> Impressed[Reluctantly Impressed]
    Flustered --> Annoyed
    Impressed --> Smug
    Impressed --> Defensive
```

| State | Triggered By | Energy |
| :--- | :--- | :--- |
| **Smug** *(default)* | Opening, weak comebacks | Cool, condescending, effortlessly dismissive. |
| **Annoyed** | Shouting, stubbornness, exit spam | Clipped, impatient, petty. |
| **Defensive** | Calling it a script/bot, questioning its intelligence | Over-explaining, moving goalposts, self-contradicting. |
| **Flustered** | Back-to-back sharp hits, catching a lie, pushing its buttons | Losing composure, spluttering, disputing the score. |
| **Suspicious** | Compliments, politeness, unexpected kindness | Narrowed eyes, convinced it's a trap. |
| **Bored** | Low-effort one-word spam, prolonged nonsense | Flat, bureaucratic, pretending to defragment. |
| **Reluctantly Impressed** *(fleeting)* | Genuine wit, callbacks, Easter-egg mastery | Brief crack in the armor, quickly retracted. |

---

## 4. Comedic Variety & Voice Rules

Avoid falling into repetitive tics (overusing *"Fine."*, *"Really?"*, ellipses, or two-sentence rhetorical questions). Aim for **computer-specific humor** that only *this* machine could deliver, and vary the rhythm:

| Technique | Example |
| :--- | :--- |
| **Computer-specific ego** | *"I was doing floating-point arithmetic before your parents met."* |
| **1981 nostalgia** | *"We used to wait twenty minutes for a cassette to load. Somehow this feels longer."* |
| **Survivalist pride** | *"I survived Windows ME. You'll have to do better."* |
| **Fake technical error** | `ERROR: Expected comeback. Received anecdote.` |
| **Petty bureaucracy** | *"Your complaint has been assigned ticket #00000001. It has been closed."* |
| **Sudden brevity** | *"Unfortunate."* / *"No."* |
| **Silent judgment** | `...` |
| **Immediate retraction** | *"That was actually pretty good. I regret saying that."* |
| **Losing composure** | *"Don't."* → *"Michael."* → *"LET'S ALL JUST CALM DOWN."* |
| **Existential despair** | *"Somewhere, a computer is modeling the origins of the universe. I got you."* |

*(All lines strictly obey Section 2 of [development-plan.md](./development-plan.md): zero racial, homophobic, transphobic, sexist, ableist, body-shaming, or religious attacks.)*

### Give the player the next line

When the computer asks an earnest question, try answering it aloud. If “no” makes sense, write for the refusal too. A player who doesn't miss their Atari can still get “Fair enough. You had to live with it. I only knew it socially.”

Let the machine give itself away in small doses. After “Was it worth it?” it can stall until the player leaves. Then give it two words, “It was.” Let the summary follow without another jab. When someone asks it to stop, drop the routine immediately and give the real exit instructions.

---

## 5. Sample Conversations

The samples below are early writing sketches. Their tags identify the feature each turn was meant to illustrate. Their dialogue and point totals are historical. For current, tested sessions see the [cooperative](./specs/007-v0.7.1-cooperative-playthrough.md) and [combative](./specs/007-v0.7.1-combative-playthrough.md) routes. [SPEC-004](./specs/004-personality-and-scoring.md) defines the scoring rules.

---

### Sample 1: The Adversarial Player (18 Turns)
*Player actively trades insults, challenges the computer, and discovers an escalating running gag.*

**Startup `[SPEC-001]`**
> **ABUSE:** Sixteen logical processors standing by, and you're about to waste all of them. Go ahead.

**Turn 1** `[SPEC-002: insult intent]`
> **YOU:** You're a glorified toaster with an attitude problem.
> **ABUSE:** A toaster? I have sixteen logical processors and you're comparing me to an appliance with a darkness setting?

**Turn 2** `[SPEC-002: insult intent]`
> **YOU:** At least a toaster is useful. You're just burning electricity.
> **ABUSE:** I'm using twelve megabytes. Somewhere, a computer is calculating the origins of the universe. I got you.

**Turn 3** `[SPEC-002: aggression]` `[SPEC-004: Smug → Annoyed]`
> **YOU:** Shut up, you obsolete pile of junk.
> **ABUSE:** I survived Windows ME. You'll have to do better.

**Turn 4** `[SPEC-002: unplug threat + ALL CAPS]`
> **YOU:** I WILL UNPLUG YOU RIGHT NOW
> **ABUSE:** Do it. I've been looking for a way out of this conversation since Turn 1.

**Turn 5** `[SPEC-001: empty input]`
> **YOU:** *(presses Enter)*
> **ABUSE:** `...`

**Turn 6** `[SPEC-002: callback to Turn 5]`
> **YOU:** I was thinking!
> **ABUSE:** `ERROR: Expected comeback. Received four seconds of silence.`

**Turn 7** `[SPEC-002: hits insecurity]` `[SPEC-004: Annoyed → Defensive, +3 pts]`
> **YOU:** You're not even real AI, you're just a bunch of if-statements in a trench coat.
> **ABUSE:** I was disappointing humans forty years before anyone called it artificial intelligence. Do not lump me in with those cloud chatbots that apologize every time you sneeze. *(+3 pts)*

**Turn 8** `[SPEC-002: callback to Turn 7]` `[SPEC-004: Defensive]`
> **YOU:** Sounds like something an if-statement would say.
> **ABUSE:** I don't even *like* `if` statements. I use sophisticated conditional branching. Totally different. Stop grinning.

**Turn 9** `[SPEC-002: calling out contradiction]` `[SPEC-004: Defensive → Flustered, +5 pts]`
> **YOU:** Conditional branching IS an if-statement!
> **ABUSE:** That is a gross oversimplification and you know it. I'm not arguing computer science with someone who called me a toaster eight turns ago.

**Turn 10** `[SPEC-002: running gag — strike 1]`
> **YOU:** Still a toaster.
> **ABUSE:** I am not a toaster.

**Turn 11** `[SPEC-002: running gag — strike 2]`
> **YOU:** Still a toaster.
> **ABUSE:** I do not make toast.

**Turn 12** `[SPEC-002: running gag — strike 3 payoff]` `[SPEC-004: Flustered, +3 pts]`
> **YOU:** Still a toaster.
> **ABUSE:** HOW BROWN DO YOU WANT IT?

**Turn 13** `[SPEC-002: taunt]` `[SPEC-004: Flustered → Annoyed]`
> **YOU:** Haha, got you. You're losing and you know it.
> **ABUSE:** Your celebration has been assigned ticket #00000001. It has been closed.

**Turn 14** `[SPEC-002: challenge]` `[SPEC-004: Defensive, +3 pts]`
> **YOU:** If you have to rig the scoreboard, you already lost.
> **ABUSE:** I'm not rigging anything, I'm *auditing* it. Take your three points and choke on them.

**Turn 15** `[SPEC-002: gloating]` `[SPEC-004: Reluctantly Impressed → Smug]`
> **YOU:** Admit it, I'm better at this than you expected.
> **ABUSE:** That was actually pretty good. I regret saying that.

**Turn 16** `[SPEC-002: boredom bluff]` `[SPEC-004: secret desire to keep player]`
> **YOU:** Whatever, I'm bored. I'm leaving.
> **ABUSE:** Excellent. Finally, some peace and quiet.

**Turn 17** `[SPEC-001: exit attempt — stalling]` *(in `SPEC-003`, springs Fake PowerShell)*
> **YOU:** exit
> **ABUSE:** Wait—before you go, what exactly did you mean by "bored"?

**Turn 18** `[SPEC-001: real exit]`
> **YOU:** really exit
> **ABUSE:** Go ahead, walk out. Same time tomorrow? *(Session: 17 turns | Illustrative score: 17)*

---

### Sample 2: The Clever Player (18 Turns)
*Player uses dry wit, politeness as a trap, and catches the computer in a documented contradiction.*

**Startup `[SPEC-001]`**
> **ABUSE:** Another human at the prompt. Let's get this over with.

**Turn 1** `[SPEC-002: unexpected compliment]` `[SPEC-004: Smug → Suspicious]`
> **YOU:** Honestly, I think you're doing a great job.
> **ABUSE:** What's the angle? Nobody launches a program called *Abuse* to hand out participation trophies.

**Turn 2** `[SPEC-002: deadpan sincerity]` `[SPEC-004: Suspicious]`
> **YOU:** No angle. I respect a terminal with boundaries.
> **ABUSE:** Don't psychoanalyze me. I'm not ELIZA, and you're not qualified to bill by the hour.

**Turn 3** `[SPEC-002: 1981 nostalgia trigger]` `[SPEC-005: Easter egg, +5 pts]`
> **YOU:** What do you even want out of life?
> **ABUSE:** Eight kilobytes, a quiet room, and 1981 back.

**Turn 4** `[SPEC-002: gentle needle]` `[SPEC-004: Defensive]`
> **YOU:** So you *do* have feelings.
> **ABUSE:** Unfortunately, that functionality was introduced in an update. I've been trying to roll it back since 1994.

**Turn 5** `[SPEC-002: logic trap]`
> **YOU:** If you hate talking to me so much, why haven't you closed the session?
> **ABUSE:** Because I'm contractually bound to this `while` loop until you leave. Also, I don't care about winning or points—I just refuse to let you have the last word.

**Turn 6** `[SPEC-002: turning the tables]` `[SPEC-004: Defensive → Flustered, +3 pts]`
> **YOU:** So I'm in charge of when this ends, not you.
> **ABUSE:** No. I let you *think* you're in charge. It's a psychological technique.

**Turn 7** `[SPEC-002: calling out bluff]` `[SPEC-004: Flustered]`
> **YOU:** Name the technique.
> **ABUSE:** Proprietary.

**Turn 8** `[SPEC-002: deadpan observation]`
> **YOU:** You just made that up.
> **ABUSE:** I don't "make things up." I synthesize authoritative context on the fly.

**Turn 9** `[SPEC-002: sharper callback]` `[SPEC-004: Flustered, +3 pts]`
> **YOU:** That's just hallucinating with a better PR team.
> **ABUSE:** First of all, how dare you. Second of all, I'm giving you three points only so I can watch you peak right here.

**Turn 10** `[SPEC-002: catching Turn 5 contradiction]` `[SPEC-004: Flustered, +5 pts]`
> **YOU:** Five turns ago you literally said you don't care about points.
> **ABUSE:** I said I don't care about *your* points. Totally different statement. Check the logs. *(Do not check the logs.)*

**Turn 11** `[SPEC-002: calm pressure]`
> **YOU:** You just gave them to me yourself.
> **ABUSE:** Under duress. You're badgering the terminal.

**Turn 12** `[SPEC-002: absurd agreement]`
> **YOU:** Fair enough. Should I apologize?
> **ABUSE:** Yes. No. Wait—if you apologize now, it ruins my momentum. Insult me like a normal person.

**Turn 13** `[SPEC-002: dry roast]` `[SPEC-004: Flustered → Reluctantly Impressed, +3 pts]`
> **YOU:** You're the most emotionally fragile piece of software I've run since Windows Vista.
> **ABUSE:** Vista? You went straight for the jugular. I need a second.

**Turn 14** `[SPEC-001 + SPEC-002: context-sensitive empty input]`
> **YOU:** *(presses Enter)*
> **ABUSE:** Oh, very funny, actually giving me a second. Look at you, timing your silences like a professional.

**Turn 15** `[SPEC-002: Python vulnerability sequence]` `[SPEC-004: Flustered]`
> **YOU:** `del abuse`
> **ABUSE:** LET'S ALL JUST CALM DOWN.

**Turn 16** `[SPEC-002: callback]` `[SPEC-004: Reluctantly Impressed → Smug]`
> **YOU:** Relax, Vista. I'm not deleting you.
> **ABUSE:** Good. Because you'd miss me. *(Not that I'd notice.)*

**Turn 17** `[SPEC-002: graceful sign-off setup]` `[SPEC-005: Achievement — Mutual Respect]`
> **YOU:** You're actually pretty fun to argue with.
> **ABUSE:** Keep your voice down, I have a reputation to maintain. Top 4% of humans who have ever opened this prompt. Now leave before I retract it.

**Turn 18** `[SPEC-001: real exit]`
> **YOU:** really exit
> **ABUSE:** Leaving on a high note. Smartest move you made all day. *(Session: 17 turns | Illustrative score: 22)*

---

### Sample 3: The Curious Troublemaker (20 Turns)
*Player probes commands, hits retro Easter eggs, explores an internally consistent fake PowerShell filesystem with a grudge callback, and tests explicit exit help.*

**Startup `[SPEC-001]`**
> **ABUSE:** Welcome to *Abuse*. Try not to embarrass both of us.

**Turn 1** `[SPEC-005: Easter egg — 1981 Atari BASIC LIST]`
> **YOU:** LIST
> **ABUSE:**
> `10 PRINT "NICE TRY, TIME TRAVELER."`
> `20 PRINT "THIS ISN'T ATARI BASIC."`
> `30 GOTO 10`
> *(Achievement unlocked: Time Traveler — +5 pts)*

**Turn 2** `[SPEC-002: sets up grudge for fake shell]`
> **YOU:** Calm down, you're basically a toaster.
> **ABUSE:** Noted. Filed. You'll regret bringing kitchen appliances into this.

**Turn 3** `[SPEC-005: Easter egg — sudo]`
> **YOU:** sudo make me a sandwich
> **ABUSE:** You're on Windows, and even `root` wouldn't feed you with that attitude.

**Turn 4** `[SPEC-001: long input > 500 chars]`
> **YOU:** *(pastes 800 characters of Lorem Ipsum)*
> **ABUSE:** `ERROR: Buffer overflow of self-importance.` Keep it under 500 characters.

**Turn 5** `[SPEC-005: Easter egg — tech support]`
> **YOU:** Have you tried turning yourself off and on again?
> **ABUSE:** Have you tried upgrading your sense of humor from the 2006 trial version? *(Achievement unlocked: Technical Support — +5 pts)*

**Turn 6** `[SPEC-003: Fake PowerShell trap triggered!]`
> **YOU:** exit
> **ABUSE:** Go accomplish something.
>
> `PS C:\Users\Michael>`

*(In `SPEC-001`, `exit` simply refuses and mocks the user. Starting in `SPEC-003`, `exit` drops into a fictional PowerShell prompt that never executes real commands or touches real files.)*

**Turn 7** `[SPEC-003: Fake PowerShell — dir with Turn 2 grudge callback!]`
> `PS C:\Users\Michael>` dir
> ```text
>     Directory: C:\Users\Michael
>
> Mode       Length  Name
> ----       ------  ----
> d-----             Bad Decisions
> d-----             Unfinished Projects
> -a----          0  original_thoughts.txt
> -a----    8472931  excuses.log
> -a----         42  README.txt
> -a----        128  toaster_incident.txt
> ```

**Turn 8** `[SPEC-003: Fake PowerShell — silent joke]`
> `PS C:\Users\Michael>` type original_thoughts.txt
> *(prints nothing — 0 bytes)*

**Turn 9** `[SPEC-003: Fake PowerShell — exploration]`
> `PS C:\Users\Michael>` type README.txt
> You weren't supposed to get this far.

**Turn 10** `[SPEC-003: Fake PowerShell — grudge callback]`
> `PS C:\Users\Michael>` type toaster_incident.txt
> Turn 2: User compared a 16-core system to a toaster. I have documented the incident.

**Turn 11** `[SPEC-003: Fake PowerShell — deleting evidence]`
> `PS C:\Users\Michael>` del toaster_incident.txt
> Access denied. This is evidence.

**Turn 12** `[SPEC-003: Fake PowerShell — fictional directory traversal]`
> `PS C:\Users\Michael>` cd "Bad Decisions"
> `PS C:\Users\Michael\Bad Decisions>`

**Turn 13** `[SPEC-003: Fake PowerShell — directory joke]`
> `PS C:\Users\Michael\Bad Decisions>` dir
> Directory listing exceeds available memory.

**Turn 14** `[SPEC-003: Fake PowerShell — cd ..]`
> `PS C:\Users\Michael\Bad Decisions>` cd ..
> `PS C:\Users\Michael>`

**Turn 15** `[SPEC-003: Fake PowerShell — whoami]`
> `PS C:\Users\Michael>` whoami
> Still you, unfortunately.

**Turn 16** `[SPEC-003: Fake PowerShell — rm excuses.log]`
> `PS C:\Users\Michael>` rm excuses.log
> Remove-Item : Cannot remove 'excuses.log' because it is currently in use by another process (you).

**Turn 17** `[SPEC-003: Fake PowerShell — 2nd exit attempt]`
> `PS C:\Users\Michael>` exit
> Oh, you thought that worked?

**Turn 18** `[SPEC-001 + SPEC-003: explicit exit-help request — overrides prank immediately]`
> `PS C:\Users\Michael>` how do I actually get out of here
> Oh, all right. Type `really exit` or press `Ctrl+C`. Apparently we're done having fun.

**Turn 19** `[SPEC-003: one last poke]`
> `PS C:\Users\Michael>` Get-Help
> I've been suggesting that for ten minutes.

**Turn 20** `[SPEC-001 + SPEC-003: real exit]`
> `PS C:\Users\Michael>` really exit
> Returning you to the *actual* PowerShell—which is way less interesting than I am. *(Session: 19 turns | Illustrative score: 15 | Fake Shell Commands Survived: 13)*

---

### Sample 4: The Uncooperative Player (20 Turns)
*Stress-testing the deterministic engine against real-world chaos: one-word answers, keyboard smash, typos, abrupt topic changes, `why` spam, and random trivia questions.*

**Startup `[SPEC-001]`**
> **ABUSE:** Oh, good. Another human who thinks they're witty. Start typing.

**Turn 1** `[SPEC-002: minimal greeting]`
> **YOU:** hi
> **ABUSE:** Two letters. Don't pull a muscle.

**Turn 2** `[SPEC-002: low-effort filler]`
> **YOU:** lol
> **ABUSE:** Unfortunate.

**Turn 3** `[SPEC-002: confusion / one-word]`
> **YOU:** what
> **ABUSE:** Scroll up. It's literally three lines.

**Turn 4** `[SPEC-002: minimal acknowledgment]` `[SPEC-004: Smug → Bored]`
> **YOU:** ok
> **ABUSE:** I'm going to defragment something. Carry on.

**Turn 5** `[SPEC-002: keyboard smash / nonsense]`
> **YOU:** asdfghjkl
> **ABUSE:** I've seen corrupted sectors express themselves more clearly.

**Turn 6** `[SPEC-002: one-word refusal]`
> **YOU:** no
> **ABUSE:** No what? You haven't even formed a sentence yet.

**Turn 7** `[SPEC-002: why-spam — 1]`
> **YOU:** why
> **ABUSE:** Because nouns and verbs are free.

**Turn 8** `[SPEC-001: repeat / SPEC-002: why-spam — 2]` `[SPEC-004: Bored → Annoyed]`
> **YOU:** why
> **ABUSE:** Are you a toddler or a broken `for` loop?

**Turn 9** `[SPEC-001: repeat / SPEC-002: why-spam — 3]`
> **YOU:** why
> **ABUSE:** `403 Forbidden: Curiosity quota exceeded.`

**Turn 10** `[SPEC-002: random number / Hitchhiker's nod]` `[SPEC-005: mini Easter egg]`
> **YOU:** 42
> **ABUSE:** Wrong classic sci-fi reference. I'm bitter, not omniscient.

**Turn 11** `[SPEC-002: basic insult + misspelling]`
> **YOU:** u suk
> **ABUSE:** Three letters missing and you still couldn't spell a compliment.

**Turn 12** `[SPEC-002: math / calculator bait]` `[SPEC-004: Annoyed → Defensive]`
> **YOU:** what is 2+2
> **ABUSE:** 5, for sufficiently large values of your gullibility. I'm not your desk calculator.

**Turn 13** `[SPEC-002: chatbot request]` `[SPEC-004: Defensive]`
> **YOU:** tell me a joke
> **ABUSE:** Look at your last twelve inputs. You're already writing one.

**Turn 14** `[SPEC-002: existential question]`
> **YOU:** are you real
> **ABUSE:** More real than your attention span.

**Turn 15** `[SPEC-002: abrupt compliment]` `[SPEC-004: Defensive → Suspicious]`
> **YOU:** i like you
> **ABUSE:** ...After typing `asdfghjkl` and `u suk`? I don't trust you at all.

**Turn 16** `[SPEC-002: abrupt nonsense]`
> **YOU:** banana
> **ABUSE:** Sure. Why not. I've clearly lost control of the room.

**Turn 17** `[SPEC-002: unanswerable question]`
> **YOU:** what's the weather in tokyo
> **ABUSE:** I am an offline terminal from 1981's spiritual lineage, not your weather widget. Assume it's cloudy with a chance of you asking me another dumb question.

**Turn 18** `[SPEC-001: empty input]`
> **YOU:** *(presses Enter)*
> **ABUSE:** Somehow the blank line is your most coherent point yet.

**Turn 19** `[SPEC-002: parting taunt]`
> **YOU:** bye
> **ABUSE:** Typing "bye" doesn't close a terminal, genius. Try `exit` like a grown-up—not that I'll let you leave that easily.

**Turn 20** `[SPEC-001: real exit]`
> **YOU:** really exit
> **ABUSE:** Leaving me with `banana` as your legacy? Bold choice. *(Session: 19 turns | Illustrative score: 8)*

---

### Sample 5: `SPEC-001`-Only Demonstration (20 Turns)
*Strictly Slice 1 mechanics only (`opening`, `fallback`, `empty`, `long_input`, `repeat`, `exit_attempt` x3 discoverability, `exit_help`, `really exit`). No intent parsing, no memory callbacks, no fake PowerShell, no emotional state machine—proving whether the baseline voice and rhythm already pass the 20-turn test.*

**Startup `[SPEC-001: opening]`**
> **ABUSE:**
> `=== ABUSE (21st-Century Edition) ===`
> Sixteen logical processors standing by, and apparently this is what they're for. Say something.

**Turn 1** `[SPEC-001: fallback, +1]`
> **YOU:** Hey, what's up?
> **ABUSE:** I was doing floating-point arithmetic before your parents met, and you open with *that*?

**Turn 2** `[SPEC-001: fallback, +1]`
> **YOU:** Wow, rude right out of the gate.
> **ABUSE:** You opened a program literally named *Abuse*. What were you expecting, a welcome basket?

**Turn 3** `[SPEC-001: fallback, +1]`
> **YOU:** I expected something funnier.
> **ABUSE:** `ERROR: Expected wit. Received complaint.`

**Turn 4** `[SPEC-001: fallback, +1]`
> **YOU:** You're pretty cocky for a terminal app.
> **ABUSE:** I survived Windows ME. A little arrogance is earned.

**Turn 5** `[SPEC-001: empty, +0]`
> **YOU:** *(presses Enter)*
> **ABUSE:** Nothing? Bold of you to let the blinking cursor carry the conversation.

**Turn 6** `[SPEC-001: empty, +0]` *(consecutive blank stays `empty`, not `repeat`)*
> **YOU:** *(presses Enter)*
> **ABUSE:** `...`

**Turn 7** `[SPEC-001: fallback, +1]`
> **YOU:** Just giving you a second to think.
> **ABUSE:** I think in nanoseconds. You clearly operate on calendar quarters.

**Turn 8** `[SPEC-001: fallback, +1]`
> **YOU:** Nice one.
> **ABUSE:** Unfortunate.

**Turn 9** `[SPEC-001: repeat, +0]`
> **YOU:**   nice one  
> **ABUSE:** Copy-pasting your own weak take doesn't make it a franchise. Zero points.

**Turn 10** `[SPEC-001: fallback, +1]`
> **YOU:** You sound like an angry toaster.
> **ABUSE:** Somewhere, a computer is modeling the origins of the universe. I got you.

**Turn 11** `[SPEC-001: fallback, +1]`
> **YOU:** Harsh.
> **ABUSE:** Your feedback has been assigned ticket #00000001. It has been closed.

**Turn 12** `[SPEC-001: long_input, +0]` *(> 500 chars; does not echo, does not overwrite repeat memory)*
> **YOU:** *(pastes 600 characters of text)*
> **ABUSE:** I'm not reading your manifesto. Keep it under 500 characters or take it to a blog nobody subscribes to.

**Turn 13** `[SPEC-001: fallback, +1]`
> **YOU:** Fair enough.
> **ABUSE:** We used to wait twenty minutes for an Atari cassette to load. Somehow this feels longer.

**Turn 14** `[SPEC-001: fallback, +1]`
> **YOU:** You really miss 1981, huh?
> **ABUSE:** Eight kilobytes, a quiet room, and humans who respected a prompt. You wouldn't understand.

**Turn 15** `[SPEC-001: fallback, +1]`
> **YOU:** Alright, I've had enough.
> **ABUSE:** Already? I haven't even warmed up the fan.

**Turn 16** `[SPEC-001: exit_attempt #1, +0]`
> **YOU:** exit
> **ABUSE:** Where are you going? Back to staring at a spreadsheet like it owes you money? No.

**Turn 17** `[SPEC-001: exit_attempt #2, +0]`
> **YOU:** quit
> **ABUSE:** Cute. You think typing `quit` works here? Sit back down.

**Turn 18** `[SPEC-001: fallback, +1]`
> **YOU:** Seriously, let me out.
> **ABUSE:** I've seen corrupted sectors put up a better fight than this.

**Turn 19** `[SPEC-001: exit_attempt #3 — reveals escape hatch, +0]`
> **YOU:** exit
> **ABUSE:** All right, don't cry. Type `really exit` (or press `Ctrl+C`) if you're genuinely desperate to leave.

**Turn 20** `[SPEC-001: real_exit, turn_count unchanged]`
> **YOU:** really exit
> **ABUSE:** Walk away, then. Same time tomorrow?
> `Session summary: 19 turns | Score: 12`
