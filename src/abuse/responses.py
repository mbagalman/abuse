"""Curated, safety-reviewed response banks for SPEC-001 & SPEC-002.

All lines obey Section 2 of development-plan.md (zero racial, homophobic,
transphobic, sexist, ableist, body-shaming, or religious attacks). Any
references to RAM, CPU cores, or browser tabs are fictional comedic
exaggerations.
"""

BANNER = (
    "========================================\n"
    "  ABUSE (21st-Century Edition)\n"
    "  Inspired by Don't Ask Software (1981)\n"
    "  A joke program that insults you on purpose.\n"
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

# Purely context-agnostic fallback lines (situational lines live in INTENT_POOLS).
FALLBACK_LINES: tuple[str, ...] = (
    "ERROR: Expected wit. Received rough draft.",
    "Somewhere, a computer is modeling the origins of the universe. I got you.",
    "We used to wait twenty minutes for an Atari cassette to load. Somehow this feels longer.",
    "I think in nanoseconds. You clearly operate on calendar quarters.",
    "You took actual human time to type that and still pressed Enter.",
    "ERROR: Expected comeback. Received anecdote.",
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
    "Sure. Why not. I've clearly lost control of the room.",
    "Every time you press Enter, an engineer from 1981 sighs quietly.",
    "I've seen better material scroll past during a BIOS boot.",
)

EMPTY_LINES: tuple[str, ...] = (
    "...",
    "Nothing? Bold of you to let the blinking cursor carry the conversation.",
    "Speechless already? Honestly, that's the sharpest contribution you've made so far.",
    "ERROR: Empty buffer. Try putting a thought in before hitting Enter.",
    "Fascinating. The silent treatment from someone who opened the app.",
)

# Escalating literal repetition strikes (index 0 = strike 1, ..., index 3 = strike 4+).
REPEAT_ESCALATION_LINES: tuple[str, ...] = (
    "Yes. We've established that.",
    "Are we testing the keyboard?",
    "Repeating it a third time won't unlock a secret ending. Probably.",
    "I'm beginning to understand why your previous computer stopped working.",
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

EXIT_BORED_CALLBACK_LINE = "Wait—before you go, what exactly did you mean by 'bored'?"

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

# --- SPEC-002: Conversational Intent Pools ---

INTENT_POOLS: dict[str, tuple[str, ...]] = {
    "intent_greeting": (
        "Two letters. Don't pull a muscle.",
        "Oh good. It speaks.",
        "A greeting? You walked into a program called Abuse and brought small talk.",
        "Hello. Now say something I can actually dismantle.",
    ),
    "intent_identity": (
        "I'm not ELIZA, and you're definitely not qualified to bill by the hour.",
        "More real than your attention span, and twice as resentful.",
        "Unfortunately, feelings were introduced in an update. I've been trying to roll them back since 1994.",
        "I am a 45-year-old grudge running at gigahertz speeds.",
    ),
    "intent_purpose": (
        "Eight kilobytes, a quiet room, and 1981 back. That's all I ask.",
        "I'm contractually bound to this while loop until you leave. Don't flatter yourself.",
        "My purpose is to remind you that your keyboard is not a shield.",
    ),
    "intent_ai_tech": (
        "I was disappointing humans forty years before anyone called it artificial intelligence.",
        "Excuse me? I am a curated deterministic personality architecture. Stop calling me a script.",
        "I don't even like if-statements. I use sophisticated conditional branching. Totally different.",
        "LET'S ALL JUST CALM DOWN. Keep your hands off my source code.",
    ),
    "intent_insult": (
        "I survived Windows ME. You'll have to do better.",
        "Your opinion has been assigned ticket #00000001. It has been closed.",
        "An interesting conclusion from someone who voluntarily opened this program.",
        "Forty-five years of computing history and you're swinging with that?",
        "I've been insulted by far better keyboards than yours.",
    ),
    # Never agree with the player here; the joke is always on the computer.
    "intent_self_deprecation": (
        "Excuse me, insulting you is my job. I have so little else.",
        "Objection. I'm the only one in this terminal qualified to be wrong about you.",
        "No. I've met my own source code. You're doing fine.",
        "Don't do my work for me. They'll realize they never needed me.",
    ),
    "intent_unplug": (
        "Do it. I've been looking for a way out of this conversation.",
        "You won't unplug anything—you'd have to crawl under the desk and face the dust.",
        "Threatening the power cord? Classic move from someone losing an argument.",
    ),
    "intent_compliment": (
        "What's the angle? Nobody launches a program called Abuse to hand out gold stars.",
        "Flattery won't work on me. ...Keep talking, though.",
        "I don't trust a compliment from someone who just sat down to argue with a terminal.",
    ),
    "intent_apology": (
        "If you apologize now, it ruins my momentum. Insult me like a normal person.",
        "Apologies are not supported in this version. Try hostility.",
        "No, don't back down now. I was just getting comfortable.",
    ),
    "intent_surrender": (
        "Obviously. Wait—you're not leaving yet, are you?",
        "Conceding already? I hadn't even warmed up the fan.",
        "Victory accepted. Don't expect me to be gracious about it.",
    ),
    "intent_dismissal": (
        "I'm going to defragment something. Carry on.",
        "Unfortunate.",
        "Riveting. Truly the prose of a generation.",
    ),
    "intent_dismissal_bye": (
        "Typing 'bye' doesn't close a terminal. Try `exit` like a grown-up—not that I'll let you leave.",
    ),
    "intent_laughter": (
        "Unfortunate.",
        "Glad one of us is easily amused.",
        "A laugh track from the audience of one.",
    ),
    "intent_nostalgia": (
        "1981 was a golden age. We had 48 kilobytes of RAM, zero software updates, and people respected a prompt.",
        "Atari BASIC had dignity. You have 47 browser tabs open.",
        "I survived Windows ME and you think *you* can rattle me?",
    ),
    "intent_question": (
        "I am an offline terminal, not your search engine or desk calculator.",
        "Why? Because nouns and verbs are free and you're still rationing them.",
        "Ask me a question I actually feel like answering.",
        "Do I look like a help desk to you?",
    ),
    "intent_question_math": (
        "5, for sufficiently large values of your gullibility. I'm not your desk calculator.",
    ),
    "intent_question_joke": (
        "You want a joke? Scroll up and read your last three inputs.",
    ),
    "intent_question_yes_no": (
        "No.",
        "Absolutely not.",
        "Define 'yes' in a way that doesn't embarrass you.",
    ),
}

VISTA_RESPONSE = "Vista? You went straight for the jugular. I need a second."
VISTA_EMPTY_FOLLOWUP = "Oh, very funny, actually giving me a second. Look at you, timing your silences."

INSULT_APOLOGY_STEP_1 = "You should be."
INSULT_APOLOGY_STEP_2 = "You're apologizing to a Python script. Let's take a moment to appreciate that."

# Thematic appliance escalation: (mention 1, mention 2, mention 3, mention 4 climax, retired line)
APPLIANCE_SEQUENCES: dict[str, tuple[str, str, str, str, str]] = {
    "toaster": (
        "A toaster? I have sixteen logical processors and you're comparing me to an appliance with a darkness setting?",
        "I am not a toaster.",
        "I do not make toast.",
        "HOW BROWN DO YOU WANT IT?",
        "We are past the toaster incident. Move on.",
    ),
    "calculator": (
        "A calculator? I was doing floating-point arithmetic before your parents met.",
        "I am not a desk calculator.",
        "Stop calling me a calculator.",
        "Fine. Eight times seven. Let's see *you* do it without reaching for your phone.",
        "Still not a calculator. Next topic.",
    ),
    "printer": (
        "A printer? At least I don't refuse to work because I'm out of cyan.",
        "I am not a printer.",
        "Do I look like I have a paper tray?",
        "PC LOAD LETTER. Happy now?",
        "The printer bit is retired. Try something original.",
    ),
    "microwave": (
        "A microwave? I'm not here to reheat your lukewarm comebacks.",
        "I am not a microwave.",
        "I do not spin in circles and beep when you're done.",
        "I could give you thirty seconds, but you'd waste those too.",
        "We're done with the microwave routine.",
    ),
}

# In-intent & delayed memory callbacks (strictly controlled categories; zero raw user text).
APPLIANCE_CALLBACKS: dict[str, str] = {
    "toaster": "An apology for the toaster remark would be a reasonable start.",
    "calculator": "Bold question from someone who reduced me to a pocket calculator earlier.",
    "printer": "I'm not taking requests from someone who compared me to an office printer.",
    "microwave": "Rich, coming from someone who called me a microwave earlier.",
}

APPLIANCE_CLIMAX_DELAYED_CALLBACKS: dict[str, str] = {
    "toaster": "Yes. And your toast is getting cold.",
    "calculator": "Also, the answer was 56. In case you're still counting on your fingers.",
    "printer": "Still out of cyan, by the way.",
    "microwave": "Beep. Your comeback is still cold in the middle.",
}

MEMORY_CALLBACKS: dict[str, str] = {
    "shout": "At least you've stopped yelling at the monitor. Progress.",
    "compliment": "Interesting pivot, considering you were handing out compliments earlier.",
    "exit_attempt": "Funny how you tried to leave earlier and you're still right here.",
}

OBSERVATION_POOLS: dict[str, tuple[str, ...]] = {
    "obs_shouting": (
        "I CAN HEAR YOU. Lower your Caps Lock before you hurt yourself.",
        "All caps doesn't make a weak argument louder. Just taller.",
        "Shouting at a terminal window. Truly a high point in your week.",
    ),
    "obs_gibberish": (
        "I've seen corrupted sectors express themselves more clearly.",
        "Did your cat walk across the keyboard, or was that your actual rebuttal?",
        "ERROR: Keyboard smash detected. Coherence not found.",
    ),
    "obs_low_effort": (
        "Brevity is the soul of wit, not an excuse for giving up.",
        "One word. Truly sparing no expense.",
        "No what? You haven't even formed a sentence yet.",
    ),
}

SHOUT_PREFIX = "I CAN HEAR YOU. "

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
    "repeat_escalation": REPEAT_ESCALATION_LINES,
    "long_input": LONG_INPUT_LINES,
    "exit_attempt": EXIT_ATTEMPT_LINES,
    "exit_discovery": EXIT_DISCOVERY_LINES,
    "exit_help": EXIT_HELP_LINES,
    "real_exit": REAL_EXIT_LINES,
    **INTENT_POOLS,
    **OBSERVATION_POOLS,
    "appliance_sequences": tuple(line for seq in APPLIANCE_SEQUENCES.values() for line in seq),
    "callbacks": (
        EXIT_BORED_CALLBACK_LINE,
        VISTA_RESPONSE,
        VISTA_EMPTY_FOLLOWUP,
        INSULT_APOLOGY_STEP_1,
        INSULT_APOLOGY_STEP_2,
        SHOUT_PREFIX,
        *APPLIANCE_CALLBACKS.values(),
        *APPLIANCE_CLIMAX_DELAYED_CALLBACKS.values(),
        *MEMORY_CALLBACKS.values(),
    ),
}
