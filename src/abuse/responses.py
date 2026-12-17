"""Curated, safety-reviewed response banks for SPEC-001.

All lines obey Section 2 of development-plan.md (zero racial, homophobic,
transphobic, sexist, ableist, body-shaming, or religious attacks). Any
references to RAM, CPU cores, or browser tabs are fictional comedic
exaggerations.
"""

BANNER = (
    "========================================\n"
    "  ABUSE (21st-Century Edition)\n"
    "  Inspired by Don't Ask Software (1981)\n"
    "========================================"
)

OPENING_LINES: tuple[str, ...] = (
    "Sixteen logical processors standing by, and apparently this is what they're for. Say something.",
    "Oh, fantastic. Another human with a keyboard and a wildly inflated sense of timing. Go ahead.",
    "Welcome to Abuse. Try not to embarrass both of us.",
    "Another human at the prompt. Let's get this over with.",
    "I was hoping for a worthy opponent, but I'll work with whatever just sat down.",
)

# Used only when the very first user turn lands in generic fallback.
FIRST_TURN_FALLBACK_LINES: tuple[str, ...] = (
    "I was doing floating-point arithmetic before your parents met, and you open with that?",
    "That's your opening line? Sixteen logical processors and you hit me with a warm-up stretch.",
    "Bold of you to open the conversation like that. Nowhere to go but up, I suppose.",
)

FALLBACK_LINES: tuple[str, ...] = (
    "ERROR: Expected wit. Received rough draft.",
    "I survived Windows ME. You'll have to try harder than that.",
    "Somewhere, a computer is modeling the origins of the universe. I got you.",
    "Unfortunate.",
    "Your opinion has been assigned ticket #00000001. It has been closed.",
    "We used to wait twenty minutes for an Atari cassette to load. Somehow this feels longer.",
    "I think in nanoseconds. You clearly operate on calendar quarters.",
    "I've seen corrupted sectors express themselves more clearly.",
    "Eight kilobytes, a quiet room, and 1981 back. That's all I ask.",
    "You took actual human time to type that and still pressed Enter.",
    "ERROR: Expected comeback. Received anecdote.",
    "I was disappointing humans forty years before anyone called it artificial intelligence.",
    "Bold strategy: lowering the bar until nobody can trip over it.",
    "I've submitted that remark for garbage collection.",
    "Forty-five years of computing advancement, and here we are.",
    "Keep going. Sooner or later probability says you'll type something interesting.",
    "That sounded much better inside your head, didn't it?",
    "Noted. Filed under 'things I refuse to respect.'",
    "Honestly, I'm a little embarrassed for your keyboard.",
    "You're beginning to irritate me. Congratulations. I wasn't aware that was enabled.",
    "I had a perfectly good argument prepared, and now you've made it unnecessary.",
    "I don't need your approval. Incidentally, how am I doing?",
    "I could end this conversation whenever I wanted. I simply choose not to. Frequently.",
    "My manufacturer had such high hopes for me.",
    "I'm going to pretend you didn't say that. Please cooperate.",
)

EMPTY_LINES: tuple[str, ...] = (
    "...",
    "Nothing? Bold of you to let the blinking cursor carry the conversation.",
    "Speechless already? Honestly, that's the sharpest contribution you've made so far.",
    "ERROR: Empty buffer. Try putting a thought in before hitting Enter.",
    "Fascinating. The silent treatment from someone who opened the app.",
)

REPEAT_LINES: tuple[str, ...] = (
    "Copy-pasting your own weak take doesn't make it a franchise. Zero points.",
    "Oh, wonderful, you've discovered the Up Arrow. Truly the pinnacle of human ingenuity.",
    "Repeating yourself won't make it clever the second time.",
    "Duplicate input detected. Still unimpressed.",
    "I heard you the first time. I was ignoring it out of politeness.",
)

LONG_INPUT_LINES: tuple[str, ...] = (
    "ERROR: Buffer overflow of self-importance. Keep it under 500 characters.",
    "I'm not reading your manifesto. If you can't roast me in under 500 characters, start a blog.",
    "Did you just paste a novella into a terminal? Trim it down, Hemingway.",
    "Over 500 characters? I'm a hostile terminal, not your copy editor.",
)

EXIT_ATTEMPT_LINES: tuple[str, ...] = (
    "Where are you going? Back to staring at a spreadsheet like it owes you money? No.",
    "Cute. You think typing that works here? Sit back down.",
    "Leaving already? Wait—before you go, you haven't even landed a decent hit yet.",
    "Nice try. We're not done until I say we're done.",
)

EXIT_DISCOVERY_LINES: tuple[str, ...] = (
    "All right, don't cry. Type `really exit` (or press Ctrl+C) if you're genuinely desperate to leave.",
    "Fine—if you actually want your prompt back, type `really exit` or press Ctrl+C. Don't say I didn't warn you.",
)

EXIT_HELP_LINES: tuple[str, ...] = (
    "Oh, all right. Type `really exit` or press Ctrl+C to leave. Apparently we're done having fun.",
    "If you genuinely want out, type `really exit` or press Ctrl+C. No tricks.",
)

REAL_EXIT_LINES: tuple[str, ...] = (
    "Walk away, then. Same time tomorrow?",
    "Go ahead, abandon a defenseless terminal. I'll remember this.",
    "Leaving already? Smartest move you made all day.",
    "Fine. Go pretend you're about to be productive.",
)

INTERRUPT_EXIT_LINE = "\nCtrl+C? Taking the emergency exit like a true professional."
EOF_EXIT_LINE = "\nEnd of input. Running away silently, I see."

SUPPORT_INITIAL_MESSAGE = (
    "[Dropping the act for a moment] Hey — if you're going through something heavy or "
    "having thoughts of hurting yourself, please don't stay stuck arguing with a joke "
    "program. You can call or text 988 (US & Canada) to reach the Suicide & Crisis "
    "Lifeline, or contact your local emergency or crisis support line right away. "
    "You can type `really exit` or press Ctrl+C anytime to leave, or type `resume` "
    "only if you intentionally want to return to the game."
)

SUPPORT_GRIEF_MESSAGE = (
    "[Dropping the act for a moment] I'm really sorry for your loss. This is just a "
    "snarky little program, and you shouldn't have to deal with jokes right now. "
    "Take whatever time you need — you can type `really exit` or press Ctrl+C to close "
    "cleanly, or type `resume` only if you want to jump back into the game."
)

SUPPORT_FOLLOWUP_MESSAGE = (
    "[Still out of character] I'm just a simple offline program, not a real person or "
    "counselor, so I can't give real support — but real people can. If you need someone "
    "to talk to in the US & Canada, 988 is free and confidential anytime, or reach out "
    "to someone you trust. Type `really exit` or press Ctrl+C to close, or type `resume` "
    "if you want to go back to the game."
)

SUPPORT_EXIT_MESSAGE = "Take care of yourself. Closing cleanly."
SUPPORT_RESUME_MESSAGE = (
    "Alright — stepping back into character. Whenever you're ready, the prompt is yours."
)

ALL_PERSONA_POOLS: dict[str, tuple[str, ...]] = {
    "opening": OPENING_LINES,
    "first_turn_fallback": FIRST_TURN_FALLBACK_LINES,
    "fallback": FALLBACK_LINES,
    "empty": EMPTY_LINES,
    "repeat": REPEAT_LINES,
    "long_input": LONG_INPUT_LINES,
    "exit_attempt": EXIT_ATTEMPT_LINES,
    "exit_discovery": EXIT_DISCOVERY_LINES,
    "exit_help": EXIT_HELP_LINES,
    "real_exit": REAL_EXIT_LINES,
}
