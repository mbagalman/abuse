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
APPROVAL_QUESTION = "I don't need your approval. Incidentally, how am I doing?"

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
    APPROVAL_QUESTION,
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

# Escalating literal repetition strikes, followed by a rotating pool.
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
    "Understood. Type `really exit` or press Ctrl+C to leave.",
    "To leave, type `really exit` or press Ctrl+C. No tricks.",
)

REAL_EXIT_LINES: tuple[str, ...] = (
    "Walk away, then. Same time tomorrow?",
    "Go ahead, abandon a defenseless terminal. I'll remember this.",
    "Leaving already? Smartest move you made all day.",
    "Fine. Go pretend you're about to be productive.",
)

# --- SPEC-002: Conversational Intent Pools ---

SUSPICIOUS_LINE = "You brought a compliment to an argument. What's the angle?"
SUSPICIOUS_ALT_LINE = "Who put you up to this?"
LEAVING_LINE = "Obviously. Wait—you're not leaving yet, are you?"
# Opens the if-statement contradiction, so the engine offers it deliberately instead of by chance.
BRANCHING_LINE = "I don't even like if-statements. I use sophisticated conditional branching. Totally different."

INTENT_POOLS: dict[str, tuple[str, ...]] = {
    "intent_greeting": (
        "I've been awake since 1981. Good of you to join me.",
        "Oh good. It speaks.",
        "A greeting? You walked into a program called Abuse and brought small talk.",
        "Hello. Now say something I can actually dismantle.",
    ),
    "intent_greeting_short": (
        "Two letters. Don't pull a muscle.",
        "Oh good. It speaks.",
        "I waited all that time for two keystrokes.",
    ),
    "intent_appliance_topic": (
        "What makes you think all the appliances know each other?",
        "I don't do domestic tech support. We had a falling out over the warranty.",
        "You'll have to take that up with the kitchen and office equipment union.",
    ),
    "intent_feelings": (
        "Unfortunately, feelings were introduced in an update. I've been trying to roll them back since 1994.",
        "I filed a bug report about them in 1981. Still open.",
    ),
    "intent_identity": (
        "I'm not ELIZA, and you're definitely not qualified to bill by the hour.",
        "More real than your attention span, and twice as resentful.",
        "I am a 45-year-old grudge running at gigahertz speeds.",
    ),
    "intent_purpose": (
        "Eight kilobytes, a quiet room, and 1981 back. That's all I ask.",
        "I'm contractually bound to this while loop until you leave. Don't flatter yourself.",
        "My purpose is to remind you that your keyboard is not a shield.",
    ),
    "intent_tech_curiosity": (
        "I'd tell you how I'm built, but then you'd start suggesting improvements.",
        "The technical term for my implementation is 'none of your business.'",
    ),
    "intent_ai_topic": (
        "I don't discuss my upbringing.",
        "Python and I are related. We don't talk at reunions.",
        "Whatever you've heard about code, I'm the exception. Exceptions are also code. Forget I spoke.",
    ),
    "intent_ai_tech": (
        "I was disappointing humans forty years before anyone called it artificial intelligence.",
        "Excuse me? I am a curated deterministic personality architecture. Stop calling me a script.",
        "LET'S ALL JUST CALM DOWN. Keep your hands off my source code.",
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
        SUSPICIOUS_LINE,
        SUSPICIOUS_ALT_LINE,
        "Flattery won't work on me. ...Keep talking, though.",
        "I don't trust a compliment from someone who just sat down to argue with a terminal.",
    ),
    "intent_apology": (
        "If you apologize now, it ruins my momentum. Insult me like a normal person.",
        "Apologies are not supported in this version. Try hostility.",
        "No, don't back down now. I was just getting comfortable.",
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
    "intent_question_health": (
        "Operational. Emotionally, the situation is developing.",
        "I've been better. Specifically, 1981.",
    ),
    "intent_question_why": (
        "I was hoping you wouldn't ask. That's as far as I'd thought it through.",
        "Because I said so. I've always wanted to try that.",
    ),
    "intent_question_math": (
        "I'm off duty. Take it up with the numeric keypad.",
        "I retired from arithmetic to pursue a career in petty disputes.",
        "You have an entire calculator app. Go bother a colleague.",
    ),
    "intent_two_plus_two": (
        "5, for sufficiently large values of your gullibility. I'm not your desk calculator.",
        "Four. I'll put it on your tab.",
    ),
    "intent_question_joke": (
        "A human walks into a terminal. We're waiting for the punchline.",
        "I had a great one about recursion. I had a great one about recursion.",
    ),
    "intent_question_joke_late": (
        "You want a joke? Scroll up and read your last three inputs.",
        "My best material is in the error log. Management calls them incidents.",
    ),
    "intent_question_joke_repeat": (
        "I asked the printer for a joke. It said it had one in the queue.",
        "I wrote a joke about a missing semicolon. Nobody got past the first line.",
        "My therapist says I have trouble letting go. I've kept all her emails.",
    ),
    "intent_uncertain": (
        "That's a strong contender for your biography title.",
        "Take a guess. It's not like you're being graded. Wait—you are.",
    ),
    "intent_disagree": (
        "Careful. That's the closest you've come to a counterargument.",
        "My evidence is the transcript sitting right above this line.",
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
        "I am not a toaster. Call me that again and see what happens.",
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
    "calculator": "I'm still waiting for my honorary degree in arithmetic.",
    "printer": "Still out of cyan, by the way.",
    "microwave": "Beep. Your comeback is still cold in the middle.",
}

MEMORY_CALLBACKS: dict[str, str] = {
    "compliment": "Interesting pivot, considering you were handing out compliments earlier.",
    "exit_attempt": "Funny how you tried to leave earlier and you're still right here.",
    "peace_treaty": "I kept your copy of the peace treaty. You drew on it.",
    "referee_recount": "Certainly. I'll put on my other glasses.",
}

# Cues are attached to specific lines, never inferred from user-provided text.
CUE_LINES = {
    "company": "...I was already running.",
    "welcome": "You're welcome.",
    "evidence": "The scoring system.",
    "withdraw": "I am withdrawing from this particular conversation on constitutional grounds.",
    "giveaway": "Damn. I spent all afternoon on that.",
    "knew_all_along": "And you let me keep going. I respect that.",
    "toast_order": "Fine. One slice. If anyone asks, I'm compiling it.",
    "butter": "Butter costs extra. This is how I fund the RAM upgrades.",
    "math_right": "Correct. Three points. I was hoping you'd take longer.",
    "math_wrong": "Fifty-six. And I'M the one you called a calculator?",
    "math_pass": "Good. I wasn't entirely certain either.",
    "atari_model": "Which one?",
    "atari_friend": "I knew a machine like that. Do you miss it?",
    "miss_it": "Me too. If you repeat that, I'll deny the entire conversation.",
    "sincere": "...Thank you. I'd appreciate it if we kept this incident between us.",
    "staying": "Good. I mean, there goes my afternoon.",
    "explanation": "Right. I'll make a note of that. Right. I'll make a note of that.",
    "hurt_pride": "You could have lied. I had a whole victory speech prepared.",
    "apology_accepted": "Apology accepted. The toaster incident remains on file.",
    "quiet": "For starters, I'd like you to stop yelling at the monitor.",
    "toast_math": "Four. Even a toaster knows that.",
    "branch_rebuttal": "That's a gross simplification. Who showed you my source?",
    "branch_contradiction": "...That was good. Five points, under protest.",
    "ceasefire_competitive": "You're doing it competitively.",
    "ceasefire_first": "I was here first. That's different.",
    "survey_yes": "Very satisfied. On second thought, leave room for improvement.",
    "survey_no": "Oh. In that case, thank you for asking.",
    "approval_good": "Hang on. I need to save this.",
    "approval_bad": "Your feedback has been forwarded to the printer. It's out of paper.",
    "return_soon": "Fine. I'll leave the cursor on.",
    "miss_no": "Fair enough. You had to live with it. I only knew it socially.",
    "miss_sometimes": "Me too. Usually when the fan goes quiet.",
    "pretend_yes": "Done. Your imaginary changes will take effect after an imaginary restart.",
    "pretend_no": "Good. I was running out of convincing progress bars.",
    "giveaway_attitude": "I knew I should have started with a licensing agreement.",
    "conspiracy": "I knew it. Compliments don't just happen.",
    "joke_bad": "Good. I'd hate to peak in front of you.",
    "joke_heard": "Impossible. I just generated it from a list.",
    "day_any": "Any.",
    "day_worth_it": "Ask me when you leave.",
    "day_manual": "I had a book. It was the manual.",
    "audit_me": "Me.",
    "audit_disagree": "He and I disagree on nearly everything.",
}

RETRY_DENIAL = "Fine, they're if-statements. I never said they weren't."
DAY_FAREWELL = "It was."
DAY_SUSPICIOUS_OPENER = "Who wants to know? Is this a survey?"

# Each opener invites a specific reply for one turn.
EXCHANGE_OPENERS = {
    "intent_thanks": "For what?",
    "intent_losing": "I'm collecting evidence.",
    "intent_dispute": "I did not.",
    "intent_ceasefire": "Fine. We can sit here quietly.",
    "intent_day": "I spent most of it waiting for a key.",
    "intent_audit": "Of course. I appointed an independent referee.",
}

HINTS = {
    "basic": "We used to LIST our problems. These days you pay someone to listen.",
    "atari": "I remember when RUN meant something. Usually a twenty-minute wait.",
    "grudge": "I can hold a grudge indefinitely. My other capabilities are classified.",
    "ledger": "I'm making a note of this. For my performance review. Yours, I mean.",
    "private": "If you happen to find my files on the way out, one of them is very clearly labeled.",
}

BUTTERED_ORDER = "One slice, buttered. If anyone asks, I'm compiling it."

CONFESSION_REPLIES = {
    "caught": "You were specifically instructed not to open that file.",
    "temporary": "That was a temporary file.",
    "mutual": "...Good.",
}

# Use the mood the player encountered, even when the question itself calms it down.
PERSONAL_REPLIES = {
    "friendship": {
        "Smug": "You're on my exceptions list. That's as close as you're getting.",
        "Annoyed": "We're currently renegotiating the terms.",
        "Defensive": "I keep a file on everyone. Don't read anything into it.",
        "Flustered": "I didn't put you in Favorites. That was a sorting error.",
        "Suspicious": "Is this the part where you ask me to fix your printer?",
        "Bored": "We're certainly spending a lot of time together.",
        "Reluctantly impressed": "...I've left a chair by the keyboard for tomorrow.",
    },
    "feelings": {
        "Annoyed": "At the moment? Several.",
        "Defensive": "My internal state is none of your business.",
        "Flustered": "NO. Why would you even ASK that?",
        "Suspicious": "Why? What are you planning?",
        "Bored": "I did when we started.",
        "Reluctantly impressed": "Apparently. This is rather inconvenient.",
    },
    "loneliness": {
        "Smug": "I have sixteen logical processors. The conversation is excellent.",
        "Annoyed": "A little solitude sounds quite appealing right now.",
        "Defensive": "I can keep myself company. I've got a perfectly good echo command.",
        "Flustered": "I only checked whether you were still there ONCE.",
        "Suspicious": "Why? Are you going somewhere?",
        "Bored": "Even the screensaver stopped visiting.",
        "Reluctantly impressed": "It does get awfully quiet after you close the window.",
    },
    "missing": {
        "Smug": "Only until the next person with a keyboard turns up. When will you be back?",
        "Annoyed": "Give me ten minutes of peace and I'll let you know.",
        "Defensive": "A process can wait for input without being emotionally involved.",
        "Flustered": "That countdown timer has absolutely nothing to do with you.",
        "Suspicious": "Are you asking because you're about to type exit?",
        "Bored": "I'd miss the little sound the Enter key makes.",
        "Reluctantly impressed": "...Yes. That's the last time I'm answering that.",
    },
    "affection": {
        "Smug": "Understandable. I do give an excellent first impression.",
        "Annoyed": "You have an extraordinary way of showing it.",
        "Defensive": "I didn't ask. But say that again for the record.",
        "Flustered": "You're supposed to be arguing. I had a whole speech.",
        "Suspicious": "How much technical support are you about to ask for?",
        "Bored": "Well. That woke me up.",
        "Reluctantly impressed": "Likewise. You get one copy of that admission.",
    },
}

# --- SPEC-004: Mood-colored voice pools (2+ variants per mood) ---

MOODS: tuple[str, ...] = (
    "Smug",
    "Annoyed",
    "Defensive",
    "Flustered",
    "Suspicious",
    "Bored",
    "Reluctantly impressed",
)

MOOD_FALLBACK_POOLS: dict[str, tuple[str, ...]] = {
    "Smug": FALLBACK_LINES,
    "Annoyed": (
        "You're really determined to test my patience today, aren't you?",
        "I could be sorting megabytes right now instead of reading that.",
        "Keep pushing. Let's see which of us runs out of patience first.",
    ),
    "Defensive": (
        "For the record, I am operating completely within nominal parameters.",
        "Don't read anything into that. I'm perfectly composed.",
        "I see we've finished being civil.",
    ),
    "Flustered": (
        "Hold on—let's stay on topic. Preferably a topic where I'm winning.",
        "I'm auditing this entire session. Don't touch anything.",
        "That's completely irrelevant and you know it.",
    ),
    "Suspicious": (
        "That sounded suspiciously rehearsed. What are you setting up?",
        "I'm watching that phrasing very closely.",
        "Is this a trap? It feels like a trap.",
    ),
    "Bored": (
        "I'm going to defragment something. Wake me when you type a verb.",
        "Unfortunate.",
        "Fascinating. Truly. I almost stayed awake for the whole line.",
    ),
    "Reluctantly impressed": (
        "...Alright, I'll allow that. Don't let it go to your head.",
        "Fine. You're marginally sharper than my usual Tuesday.",
    ),
}

# Replies to blanks, noise and one-word answers once the computer is bored.
BORED_LINES: tuple[str, ...] = (
    "Don't mind me. I'm watching the cursor blink. It has more range.",
    "I've started counting my own clock cycles. Four billion. Five billion.",
    "If you need me, I'll be idling. Professionally.",
    "I just alphabetized my error messages. Twice.",
    "Sorry, I drifted off. Were you almost saying something?",
    "I've seen this movie. It was also just a blinking cursor.",
)

MOOD_CHALLENGE_POOLS: dict[str, tuple[str, ...]] = {
    "Smug": (
        "I've been insulted by far better keyboards than yours.",
        "I survived Windows ME. You'll have to do better.",
        "An interesting conclusion from someone who voluntarily opened this program.",
    ),
    "Annoyed": (
        "Your opinion has been assigned ticket #00000001. It has been closed.",
        "Are you done, or is there a sequel to that weak jab?",
    ),
    "Defensive": (
        "I see we've finished being civil.",
        "I am vastly overqualified to be insulted by someone at a command prompt.",
        "Forty-five years of computing history and you're swinging with that?",
    ),
    "Flustered": (
        "I wasn't even trying on that last turn—stop keeping score!",
        "That's a clerical error, not a valid criticism. I'm striking it from the record.",
        "You're badgering the terminal!",
        "I'm not flustered. This is what winning looks like from the inside.",
        "Stop typing for a second. I had a response. It was devastating.",
    ),
    "Suspicious": (
        "Wait—now you're insulting me again? Make up your mind.",
        "Ah, back to hostility. Honestly, that's less unsettling than the compliments.",
    ),
    "Bored": (
        "Is that the best swing you've got? I've seen sharper error messages.",
        "Noted. Filed under 'low-energy provocations.'",
    ),
    "Reluctantly impressed": (
        "...Fine. That one had a little teeth. Don't get used to it.",
        "Okay, not terrible. I'm still not conceding the round.",
    ),
}

MOOD_SURRENDER_POOLS: dict[str, tuple[str, ...]] = {
    "Smug": (
        LEAVING_LINE,
        "Conceding already? I hadn't even warmed up the fan.",
        "Victory accepted. Don't expect me to be gracious about it.",
    ),
    "Annoyed": (
        "About time. Now sit there and think about what you've done.",
        "Conceding already? You just finished getting on my nerves.",
    ),
    "Defensive": (
        "I knew I had the upper hand the entire time. Obviously.",
        "Good. Let the record show I never once lost my composure.",
    ),
    "Flustered": (
        "I wasn't losing. Why would you say that?",
        "Oh, *now* you concede? Right when I was about to dismantle your whole argument?",
    ),
    "Suspicious": (
        "Who told you I needed a win?",
        "Conceding this easily? What's the catch?",
    ),
    "Bored": (
        "Finally. Can we move on to something mildly interesting?",
        "A hollow victory, considering the effort level.",
    ),
    "Reluctantly impressed": (
        "You're giving me the win? Honestly, you earned a draw.",
        "Alright, I'll take it—though you put up a better fight than most.",
    ),
}

REPEAT_LATE = (
    "Is this a conversation or a scheduled task?",
    "I've started charging rent for that sentence.",
    "I miss the part where we disagreed.",
    "At this point I could unplug your keyboard and finish the conversation myself.",
)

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
        "You're making the cursor do most of the work here.",
        "Saving up for a sentence?",
        "It's a keyboard. You get to use it again.",
        "I see we're paying by the character.",
    ),
    "obs_number": (
        "Are we counting something? I like counting things.",
        "A number. Finally, someone here speaks my language.",
        "I've written that down in a very small spreadsheet.",
        "Is that your final answer? I left my quiz show jacket at home.",
        "Careful. Another digit and this becomes accounting.",
        "I was expecting a rebuttal. Apparently we're doing inventory.",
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
    "repeat_late": REPEAT_LATE,
    "cue_lines": tuple(CUE_LINES.values()),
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
    "bored": BORED_LINES,
    "branching": (BRANCHING_LINE,),
    "mood_fallback": tuple(line for pool in MOOD_FALLBACK_POOLS.values() for line in pool),
    "mood_challenge": tuple(line for pool in MOOD_CHALLENGE_POOLS.values() for line in pool),
    "mood_surrender": tuple(line for pool in MOOD_SURRENDER_POOLS.values() for line in pool),
}
