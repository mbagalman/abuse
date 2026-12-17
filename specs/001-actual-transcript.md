# SPEC-001 Actual Engine Transcript (v0.1.1 Baseline)

> **Purpose:** An unedited, reproducible 20-turn transcript generated directly by `abuse.engine.Engine(rng=random.Random(42))` on v0.1.1 (with shuffle-bag selection enabled). Use this as an honest baseline to measure how much smarter and funnier `SPEC-002` feels on the exact same inputs.

* **Seed:** `42`
* **Unique fallback lines used:** 11 of 11 (0 repeats)
* **Note:** Turns like `T02` (`who are you`), `T09` (`toaster`), `T11` (`what do you want`), and `T13` (`sorry`) intentionally fall through to generic fallback in Slice 1; matching them contextually is the core goal of `SPEC-002`.

```text
OPENING: Sixteen logical processors standing by, and apparently this is what they're for. Say something.

T01 [fallback, +1]     YOU: hi
                       ABUSE: I was doing floating-point arithmetic before your parents met, and you open with that?

T02 [fallback, +1]     YOU: who are you
                       ABUSE: Your opinion has been assigned ticket #00000001. It has been closed.

T03 [fallback, +1]     YOU: you are a python script
                       ABUSE: My manufacturer had such high hopes for me.

T04 [fallback, +1]     YOU: whatever
                       ABUSE: Unfortunate.

T05 [empty, +0]        YOU: (empty)
                       ABUSE: Fascinating. The silent treatment from someone who opened the app.

T06 [empty, +0]        YOU: (empty)
                       ABUSE: Speechless already? Honestly, that's the sharpest contribution you've made so far.

T07 [fallback, +1]     YOU: nice one
                       ABUSE: I don't need your approval. Incidentally, how am I doing?

T08 [repeat, +0]       YOU: NICE ONE
                       ABUSE: Duplicate input detected. Still unimpressed.

T09 [fallback, +1]     YOU: you sound like a toaster
                       ABUSE: Noted. Filed under 'things I refuse to respect.'

T10 [fallback, +1]     YOU: I will unplug you
                       ABUSE: Somewhere, a computer is modeling the origins of the universe. I got you.

T11 [fallback, +1]     YOU: what do you want
                       ABUSE: Honestly, I'm a little embarrassed for your keyboard.

T12 [fallback, +1]     YOU: lol
                       ABUSE: I've submitted that remark for garbage collection.

T13 [fallback, +1]     YOU: sorry
                       ABUSE: I survived Windows ME. You'll have to try harder than that.

T14 [long_input, +0]   YOU: (520 characters of 'x')
                       ABUSE: I'm not reading your manifesto. If you can't roast me in under 500 characters, start a blog.

T15 [fallback, +1]     YOU: you win
                       ABUSE: ERROR: Expected wit. Received rough draft.

T16 [exit_attempt, +0] YOU: exit
                       ABUSE: Where are you going? Back to staring at a spreadsheet like it owes you money? No.

T17 [exit_attempt, +0] YOU: quit
                       ABUSE: Cute. You think typing that works here? Sit back down.

T18 [exit_help, +0]    YOU: how do I close the game
                       ABUSE: If you genuinely want out, type `really exit` or press Ctrl+C. No tricks.

T19 [exit_attempt, +0] YOU: exit
                       ABUSE: Fine—if you actually want your prompt back, type `really exit` or press Ctrl+C. Don't say I didn't warn you.

T20 [real_exit, +0]    YOU: really exit
                       ABUSE: Leaving already? Smartest move you made all day.
                       Session summary: 19 turns | Score: 11
```
