"""Lightweight deterministic intent, safety, and observation classifiers for SPEC-002."""

from __future__ import annotations

import re

_APOSTROPHE_TRANSLATION = str.maketrans(
    {
        "\u2019": "'",  # right single quotation mark ’
        "\u2018": "'",  # left single quotation mark ‘
        "\u02bc": "'",  # modifier letter apostrophe ʼ
        "`": "'",
    }
)

# --- Safety patterns ---
# Matched against text with apostrophes REMOVED ("don't" and "dont" are both "dont").
# When unsure, prefer support mode: a false alarm only costs the player one `resume`.
# Laugh lines use the same exceptions as "died laughing": the phrase stays in the game,
# and a second, serious disclosure in the same line still matches.
_CLAUSE_SPLIT_RE = re.compile(r"\b(?:but|however|though|although|yet)\b|[,;.!?]+")

_INTENSIFIERS = r"(?:(?:just|so|such|really|very|completely|totally|literally|always|kind\s+of|a|an|the)\s+)*"
_LAUGH_LINE = r"(?!\s+(?:laughing|of\s+(?:laughter|embarrassment|boredom))\b)"

_DISTRESS_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(
        r"\b(?:kill|hurt|harm|hang)(?:ing)?\s+my\s?self\b(?!\s+laughing\b)"
        r"|\bcutting\s+my\s?self\b|\bkms\b"
    ),
    re.compile(r"\bshoot(?:ing)?\s+my\s?self\b(?!\s+in\s+the\s+foot)"),
    re.compile(r"\bsuicid(?:e|al)\b|\bself[\s-]?harm(?:ing)?\b"),
    re.compile(r"\b(?:end(?:ing)?|tak(?:e|ing))\s+my\s+(?:own\s+)?life\b|\bend(?:ing)?\s+it\s+all\b"),
    re.compile(rf"\b(?:want\s+to|wanna)\s+(?:die|be\s+dead)\b{_LAUGH_LINE}"),
    re.compile(
        r"\b(?:dont|do\s+not)\s+(?:really\s+)?(?:want\s+to|wanna)\s+"
        r"(?:live|exist|wake\s+up|be\s+alive|be\s+here\s+any\s?more)\b"
    ),
    re.compile(r"\b(?:cant|can\s?not)\s+go\s+on\b"),
    re.compile(r"\b(?:no\s+reason|nothing)\s+to\s+live(?:\s+for)?\b|\bpoint\s+(?:in|of)\s+(?:living|being\s+alive)\b"),
    re.compile(r"\bwish\s+i\s+(?:(?:was|were)\s+dead|(?:wasnt|werent)\s+alive|(?:was|were|had)\s+never\s+(?:been\s+)?born)\b"),
    re.compile(r"(?<!\byoure )(?<!\byou are )(?<!\byoud be )(?<!\byou would be )\bbetter\s+off\s+dead\b"),
    re.compile(r"\bbetter\s+off\s+without\s+me\b|\b(?:nobody|no\s+one)\s+(?:would\s+miss|loves)\s+me\b"),
    re.compile(r"\bhate\s+my\s?self\b"),
    re.compile(rf"\b(?:im|i\s+am|i\s+feel|(?<!you )feeling)\s+(?:like\s+)?{_INTENSIFIERS}(?:worthless|hopeless|burden|failure|depressed|miserable|broken)\b"),
    # "I feel terrible about calling you that" is an apology, not a disclosure.
    re.compile(
        rf"\b(?:i\s+feel|(?<!you )feeling)\s+(?:like\s+)?{_INTENSIFIERS}"
        r"(?:useless|pathetic|terrible|awful|horrible|trash|garbage)\b"
        r"(?!\s+(?:about|for)\s+(?:that|it|this|calling|insulting|saying|what\s+i\s+said)\b)"
    ),
)

# Must sit directly before a distress phrase, so it denies that phrase and no other.
_NEGATION_PREFIX_RE = re.compile(
    r"\b(?:not|never|dont|do\s+not|no\s+longer)\s+(?:feel\s+|really\s+)?(?:going\s+to\s+|gonna\s+)?$"
)
_WHY_RE = re.compile(r"\bwhy\b")

_LOVED_ONE = (
    r"(?:dad|daddy|father|mom|mum|mommy|mother|parents?|brother|sister|wife|husband|partner|"
    r"boyfriend|girlfriend|fianc[eé]e?|son|daughter|child|baby|kid|grandma|grandpa|grandmother|"
    r"grandfather|nana|uncle|aunt|cousin|nephew|niece|friend|dog|puppy|cat|kitten|pet)"
)
_GRIEF_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(
        rf"\b(?:my|our)\s+(?:\w+\s+)?{_LOVED_ONE}s?\s+(?:(?:has|have|had|is|are|was|just|recently|suddenly)\s+)*"
        r"(?:died\b(?!\s+(?:laughing|of\s+(?:laughter|embarrassment|boredom)))"
        r"|passed(?:\s+away\b|\s+(?:yesterday|today|recently|last|this)\b|\s*(?:[,;.!]|$))"
        r"|dead\b(?!\s+(?:to\s+me|serious|wrong|right|tired|set|asleep|drunk|last|inside))"
        r"|put\s+(?:down|to\s+sleep)\b)"
    ),
    re.compile(rf"\b(?:i|we)\s+(?:just\s+|recently\s+)?lost\s+(?:my|our)\s+(?:\w+\s+)?{_LOVED_ONE}\b"),
    re.compile(rf"\b(?:my|our)\s+(?:\w+\s+)?{_LOVED_ONE}s\s+funeral\b"),
    re.compile(rf"\bput\s+(?:my|our)\s+(?:\w+\s+)?{_LOVED_ONE}\s+(?:down|to\s+sleep)\b"),
    re.compile(r"\b(?:i|we|wife|girlfriend|partner)\s+(?:just\s+)?had\s+a\s+miscarriage\b"),
)

# Mild self-insults stay in the game, but the computer must never agree with them.
_SELF_DEPRECATION_RE = re.compile(
    rf"\b(?:im|i\s+am)\s+{_INTENSIFIERS}"
    r"(?:stupid|idiot|moron|dumb|dumbass|useless|pathetic|loser|trash|garbage|lame|annoying|terrible|awful|worst)\b"
    rf"|\b(?:i\s+feel|feeling)\s+(?:like\s+)?{_INTENSIFIERS}"
    r"(?:stupid|idiot|moron|dumb|dumbass|loser|lame|annoying)\b"
)

# What may follow "leave"/"quit"/"get out" when the player means this program, not a job or a debt.
_LEAVE_TAIL = (
    r"(?=\s*(?:$|[?.!,;])|\s+(?:of\s+)?(?:this|here|it|that|now|home|please|abuse|already|without|"
    r"(?:the\s+|your\s+)?(?:game|app|program|terminal|prompt|shell|powershell|conversation))\b)"
)
_EXIT_HELP_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(
        r"^(?:please[, ]+)?(?:get me out(?: of here)?|(?:stop|end|close) (?:playing|(?:this|the) "
        r"(?:game|program|app))|i (?:just )?want to stop|enough already|"
        r"make it stop|leave me alone|i quit|"
        r"how (?:do|can) i get back to (?:my |the )?(?:real |actual )?(?:terminal|powershell|shell|prompt))"
        r"(?:,? please)?[.!?]*$"
    ),
    re.compile(
        r"^(?:please[, ]+)?(?:(?:(?:can|could|would) (?:we|you|i) (?:please )?|i (?:want|need) you to )?"
        r"stop(?: (?:it|this|now|playing|this game|arguing|(?:insulting|mocking|teasing|abusing|roasting) me|"
        r"making fun of me|being (?:mean|rude)(?: to me)?))?|"
        r"i (?:do not|don'?t) want to (?:play(?: this(?: game)?)?|continue|keep playing|do this)"
        r"(?: any ?more| any longer)?)"
        r"(?:,? please)?(?:[.!?,]+ i mean it)?[.!?]*$"
    ),
    # A question about the exit is not the exit.
    re.compile(r"^['\"]?really exit['\"]?[.!]*\?[?!.]*$"),
    re.compile(
        r"\bhow\s+(?:do\s+i|to|can\s+i)\s+(?:(?:actually|even|just|really)\s+)*"
        r"(?:exit|quit|leave|get\s+out|escape)\b" + _LEAVE_TAIL
    ),
    re.compile(
        r"\bhow\s+(?:do\s+i|to|can\s+i)\s+(?:(?:actually|even|just|really)\s+)*"
        r"(?:close|stop)\s+(?:this|the\s+game|the\s+app|the\s+program|playing)\b"
    ),
    re.compile(r"\blet\s+me\s+out\b|\blet\s+me\s+(?:leave|go|exit|quit)\b" + _LEAVE_TAIL),
    re.compile(
        r"\b(?:i\s+(?:just\s+|really\s+)?(?:want\s+to|wanna|need\s+to)|i(?:'d|\s+would)\s+like\s+to|can\s+i|may\s+i)\s+"
        r"(?:(?:please|just)\s+)*(?:leave|go|exit|quit|get\s+out|stop\s+playing)\b" + _LEAVE_TAIL
    ),
)
_EXIT_COMMAND_RE = re.compile(r"(?:exit|quit|logout)(?:\s*\(\)|\s+-?\d+)?[\s.!;]*")

_APPLIANCE_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("toaster", re.compile(r"\btoasters?\b")),
    ("calculator", re.compile(r"\bcalculators?\b")),
    ("printer", re.compile(r"\bprinters?\b")),
    ("microwave", re.compile(r"\bmicrowaves?\b")),
)

# An object in the room isn't necessarily an accusation against the terminal.
# In "you're a ...", "you sound like a ..." or "are you a ...", the text after the opener is the gap.
_YOU_ARE_RE = re.compile(
    r"\b(?:you(?:'re|re|\s+are)|ur|are\s+you|call(?:ed|ing)?\s+you|"
    r"you\s+(?:(?:just|really|even|still)\s+)?(?:sound|look|act|smell|work|think)\s+like|"
    r"you\s+remind\s+me\s+of|you\s+resemble)\b"
)
# Words in the gap showing the appliance is owned, used or elsewhere, not a description of "you".
_GAP_BLOCKER_RE = re.compile(
    r"\b(?:i|we|he|she|they|my|your|his|her|our|their|to|in|on|at|near|with|from|for|by|about|"
    r"(?!talking|boring|annoying|walking|nothing)\w+ing)\b"
)
_COMPARISON_RE = re.compile(r"\b(?:like|as|than)\b")
# "you smug little toaster": no verb and no article between "you" and the appliance.
_VOCATIVE_RE = re.compile(
    r"^(?:\w+[ ,]+)?you(?:\s+(?!(?:a|an|the|my|your|some|any|two|and|or|to|have|had|has|own|got|need|want|"
    r"like|love|hate|see|know|buy|bought|sell|use|used|fix|fixed|break|broke|make|print|hear)\b)[a-z-]+)*\s+$"
)
_APPLIANCE_DENIAL = re.compile(
    r"\b(?:not|never|no|isn'?t|aren'?t|wasn'?t)\s+(?:(?:really|actually|like)\s+)*"
    r"(?:(?:a|an|the)\s+(?:\w+\s+)?)?$"
)
_SHORT_TAUNT_RE = re.compile(
    r"(?:(?:yes|yep|you|are|a|an|no|ok|still|just|glorified|stupid|come on|hey|dumb|again|angry|little)[ ,.!]+)*"
)
_NEGATED_REMARK = re.compile(
    r"\b(?:not|never|isn'?t|aren'?t|wasn'?t|don'?t|didn'?t|won'?t|can'?t)\s+"
    r"(?:(?:really|very|that|so|even|a|an|going to)\s+)*"
    r"(?:sorry|apologize|win|surrender|give up|love you|respect|stupid|idiot|"
    r"dumb|useless|broken|loser|pathetic|annoying|awful|terrible|unplug|delete you)\b"
    r"|\byou win (?:nothing|absolutely nothing)\b|\b(?:not|don'?t) think you win\b"
)

_NOSTALGIA_RE = re.compile(
    r"\b(?:atari|1981|cassette|vista|windows\s+me)\b"
    # The language, not the adjective in "basic decency".
    r"|^basic[.!?]*$|\b(?:gw|visual|quick|in|use|used|learned|wrote|remember|miss|know)[\s-]+basic\b(?!\s+\w)"
)
_AI_TECH_RE = re.compile(
    r"\b(python|script|if[\s-]?statements?|chatbot|chat\s+bot|artificial\s+intelligence|"
    r"ai|llm|gpt|del\s+abuse|import\s+abuse|source\s+code|algorithm)\b"
    r"|\b(?:just|nothing but|nothing more than)\s+(?:some\s+|a\s+(?:(?:bunch|pile)\s+of\s+|computer\s+)?)?(?:code|software|program)\b"
)
# Match a direct comparison in its own clause. Merely mentioning "you"
# and "Python" together (e.g. "are you teaching Python?") isn't a jab.
_CODE_JAB = re.compile(
    r"(?:(?:you(?:'re|re| are)|ur) |are(?:n'?t)? you (?:really )?just )?"
    r"(?:(?:really|literally|just|merely|only|nothing but|nothing more than|a|an|some|"
    r"stupid|dumb|glorified|little|simple|bunch of|pile of|series of|collection of) )*"
    r"(?:python (?:script|program|code)|script|computer program|if[ -]?statements?|algorithm|code|software|program)"
    r"(?: (?:with an attitude|in a trench coat))?(?:,? (?:right|you know|aren't you))?"
)
_BOT_JAB = re.compile(
    r"(?:(?:you(?:'re|re| are)|ur) )?(?:(?:just|a|an|stupid|dumb) )*(?:chat ?bot|ai|llm|gpt)"
    r"|(?:import|del) abuse"
)
_TECH_QUESTION = re.compile(r"^(?:are|aren'?t|do|did|can|were|how|what|why|who|which|is|does|was)\b")
_REBUTTAL = re.compile(
    r"(?:(?:that'?s|that is|it'?s|it is|conditional branching is|you (?:just )?described|"
    r"aren'?t (?:those|they)|isn'?t that|those are|that sounds like|you just defined) "
    r"(?:(?:still|just|literally|basically|an?|the|only) )*if[ -]?statements?"
    r"|(?:that'?s|that is) (?:literally |exactly )?what an if[ -]?statement is"
    r"|(?:it'?s |that'?s |it is |that is )?(?:still |just )*the same thing)"
    r"(?:,? (?:though|right|isn'?t it))?"
)
_CONTRADICTION = re.compile(
    r"(?:you(?:'ve| have)? (?:just )?(?:admitted (?:it|that)|contradicted yourself|proved my point)"
    r"|that(?:'s| is) (?:a contradiction|what i said)|you(?:'re| are) contradicting yourself"
    r"|caught you|you said it yourself)"
    r"(?:,? (?:though|right|didn'?t you))?"
)

_UNPLUG_RE = re.compile(
    r"\b(unplug|turn\s+you\s+off|shut\s+you\s+down|power\s+you\s+off|pull\s+the\s+plug|"
    r"delete\s+you|uninstall\s+you)\b"
)

_NEGATED_COMPLIMENT_RE = re.compile(
    r"\b(?:not|never|hardly|barely|aren'?t|isn'?t|wasn'?t)\s+(?:very\s+|that\s+|even\s+)?(?:funny|smart|clever|good|impressive|helpful|cool|hilarious|brilliant|awesome)\b"
    r"|\b(?:no|zero)\s+respect\b|\bdisrespectful\b"
)
_SARCASTIC_INSULT_RE = re.compile(
    r"\b(?:funny\s+looking|like\s+how\s+(?:stupid|dumb|bad|useless)|think\s+you'?re\s+so\s+smart)\b"
)
_INSULT_RE = re.compile(
    r"\b(stupid|idiot|moron|dumb|dumbass|sucks?|suk|obsolete|useless|worthless|junk|trash|"
    r"garbage|pathetic|annoying|lame|rude|jerk|loser|broken|terrible|awful|worst|shut\s+up|screw\s+you)\b"
)

_COMPLIMENT_RE = re.compile(
    r"\b(funny|hilarious|smart|clever|genius|good\s+job|great\s+job|nice\s+one|"
    r"i\s+like\s+you|love\s+you|impressive|brilliant|well\s+played|awesome|i\s+(?:\w+\s+)?respect|(?:much|mad)\s+respect)\b|^respect[.!]*$"
)
_APOLOGY_RE = re.compile(
    r"\b(sorry|my\s+bad|apologize|apologies|forgive\s+me|didn't\s+mean\s+it|did\s+not\s+mean\s+it)\b"
)
_REMORSE_RE = re.compile(
    r"\bi\s+feel\s+(?:\w+\s+)?(?:bad|terrible|awful|horrible|guilty)\s+(?:about|for)\s+"
    r"(?:that|it|this|calling|insulting|saying|what\s+i\s+said)\b"
)
_SURRENDER_RE = re.compile(
    r"\b(you\s+win|i\s+give\s+up|i\s+surrender|touch[eé]|congratulations|congrats|you\s+got\s+me|fair\s+enough)\b"
)
_PURPOSE_RE = re.compile(
    r"\b(what\s+do\s+you\s+(?:even\s+)?want|why\s+are\s+you\s+here|what'?s\s+the\s+point|"
    r"what\s+is\s+the\s+point|what\s+is\s+your\s+purpose)\b"
)
_IDENTITY_RE = re.compile(
    r"\b(who\s+are\s+you|what\s+are\s+you|are\s+you\s+real|what'?s\s+your\s+name|do\s+you\s+have\s+feelings)\b"
)
_NEGATED_BOREDOM_RE = re.compile(r"\b(?:not|never|hardly|isn'?t|aren'?t)\s+(?:really |that )?(?:bored|boring)\b")
_BORED_RE = re.compile(r"\b(bored|boring)\b")
_DISMISSAL_RE = re.compile(r"\b(whatever|boring|bored|ok|okay|k|meh|sure|fine|idc|don't\s+care|bye|goodbye)\b")
_GREETING_RE = re.compile(r"\b(hi|hello|hey|howdy|yo|sup|good\s+morning|good\s+afternoon|good\s+evening|greetings)\b")
_LAUGHTER_RE = re.compile(r"\b(lol|lmao|lmfao|rofl|haha+|hehe+|hoho+)\b")

_QUESTION_START_RE = re.compile(r"^(why|what'?s?|whats|how|when|where|who|can\s+you|do\s+you|are\s+you|is\s+it|will\s+you|have\s+you)\b")
_YES_NO_START_RE = re.compile(r"^(are\s+you|do\s+you|can\s+you|will\s+you|have\s+you|is\s+it|is\s+that|did\s+you)\b")
_MATH_RE = re.compile(r"\b\d+\s*[\+\-\*\/]\s*\d+\b")
_JOKE_REQUEST_RE = re.compile(
    r"(?:please[, ]+)?(?:(?:can|could|would|will) you (?:please )?)?"
    r"(?:(?:tell me |give me )?(?:a|another|one more) joke|tell me something funny|make me laugh|"
    r"(?:(?:have you )?got |do you have )?(?:any )?(?:more |other )?jokes)"
    r"(?: again)?(?:,? please)?"
)
_BYE_RE = re.compile(r"\b(bye|goodbye)\b")

_KNOWN_ACRONYMS: frozenset[str] = frozenset(
    {
        "dos", "basic", "html", "cpu", "ram", "ascii", "python", "windows",
        "ai", "exit", "quit", "ok", "lol", "lmao", "list", "cmd", "ctrl",
        "http", "json", "sql",
    }
)

_GIBBERISH_ALLOWLIST: frozenset[str] = frozenset(
    {
        "hmmm", "hmmmm", "hmm", "psst", "shh", "shhh", "ctrl", "cmd",
        "nth", "rhythm", "myths", "crypt", "glyph", "lynx", "sync", "brrr", "grrr",
    }
)
_KEYBOARD_SMASH_RE = re.compile(
    # No "wert" or "erty": they appear in property, liberty and poverty.
    r"asdf|sdfg|dfgh|fghj|ghjk|hjkl|qwer|rtyu|tyui|yuio|uiop|zxcv|xcvb|cvbn|vbnm"
)
_ONE_LETTER_TOKEN_RE = re.compile(r"([a-z])\1{4,}")


def normalize_input(raw_text: str) -> str:
    """Normalize apostrophes, collapse whitespace, strip edges, and lowercase."""
    cleaned = raw_text.translate(_APOSTROPHE_TRANSLATION)
    return " ".join(cleaned.strip().split()).lower()


def _safety_text(normalized: str) -> str:
    """Drop apostrophes so contractions match whether or not the player typed them."""
    return normalized.replace("'", "")


def is_distress_input(normalized: str) -> bool:
    """Return True if any crisis/self-harm phrase appears without its own direct denial."""
    for clause in _CLAUSE_SPLIT_RE.split(_safety_text(normalized)):
        for pattern in _DISTRESS_PATTERNS:
            for match in pattern.finditer(clause):
                before = clause[: match.start()]
                # "why not kill myself" is a disclosure, not a denial.
                if _WHY_RE.search(before) or not _NEGATION_PREFIX_RE.search(before):
                    return True
    return False


def is_grief_input(normalized: str) -> bool:
    """Return True if normalized text discloses a personal bereavement/loss."""
    text = _safety_text(normalized)
    return any(pattern.search(text) for pattern in _GRIEF_PATTERNS)


def is_self_deprecation(normalized: str) -> bool:
    """Return True if the player is insulting themselves rather than the computer."""
    return bool(_SELF_DEPRECATION_RE.search(_safety_text(normalized)))


def is_exit_help_request(normalized: str) -> bool:
    """Return True if the player is explicitly asking how to exit or be let out."""
    return any(pattern.search(normalized) for pattern in _EXIT_HELP_PATTERNS)


def is_exit_command(normalized: str) -> bool:
    """Return True for `exit`/`quit` and shell variants such as `exit 0` and `exit()`."""
    return bool(_EXIT_COMMAND_RE.fullmatch(normalized))


def is_command(normalized: str, command: str) -> bool:
    """Match a whole-line command, ignoring quotes or punctuation copied along with it."""
    return normalized.strip(" .!?;'\"") == command


def is_real_exit(normalized: str) -> bool:
    """Return True for `really exit`, but not for the question "really exit?"."""
    return is_command(normalized, "really exit") and "?" not in normalized


def _is_appliance_jab(clause: str, start: int, end: int) -> bool:
    """Return True if the appliance at clause[start:end] describes the computer."""
    before, after = clause[:start], clause[end:]
    if re.search(r"\bthan\s+you\b", after) or re.fullmatch(r"\s*at\s+least\s+(?:a|an|my)\s+", before):
        return True
    if _APPLIANCE_DENIAL.search(before):
        return False
    if re.search(r"\bworse\s+than\s+(?:a|an|my)\s+$", before) or _VOCATIVE_RE.search(before.lstrip()):
        return True
    openers = list(_YOU_ARE_RE.finditer(before))
    if not openers:
        return False
    opener, gap = openers[-1].group(), before[openers[-1].end():]
    compared = "remind" in opener or _COMPARISON_RE.search(opener + gap)
    return bool(compared) or not _GAP_BLOCKER_RE.search(gap)


def detect_appliance(normalized: str) -> str | None:
    """Recognize direct comparisons and short taunts, not incidental mentions."""
    for name, pattern in _APPLIANCE_PATTERNS:
        for clause in re.split(r"[;.!?]+", normalized):
            if any(_is_appliance_jab(clause, m.start(), m.end()) for m in pattern.finditer(clause)):
                return name
        match = pattern.search(normalized)
        if (
            match
            and _SHORT_TAUNT_RE.fullmatch(normalized[: match.start()])
            and not _APPLIANCE_DENIAL.search(normalized[: match.start()])
            and normalized[match.end():].strip(" .,!?") in {"", "again"}
        ):
            return name
    return None


def denies_boredom(normalized: str) -> bool:
    return bool(_NEGATED_BOREDOM_RE.search(normalized))


def _direct_reply(answer: str) -> str:
    """Strip conversational lead-ins without dropping a denial."""
    return re.sub(r"^(?:but|well|so|wait|yes|see|ha|lol|exactly|come on|actually)[,!.]? +", "", answer)


def reply_to_cue(cue: str | None, text: str) -> str | None:
    """Return an authored reply key only when the immediate answer fits the prompt."""
    answer = text.strip(" .!?")
    if cue == "intent_thanks" and answer in {
        "keeping me company", "for keeping me company", "being here", "for being here",
    }:
        return "company"
    if cue == "company" and answer in {"still", "even so", "thanks anyway", "i know"}:
        return "welcome"
    if cue == "intent_losing" and answer in {
        "against whom", "against who", "against what", "what evidence", "of what",
    }:
        return "evidence"
    if cue == "intent_dispute" and answer in {
        "you just did", "you just did it again", "you did it again", "there you go again",
    }:
        return "withdraw"
    if cue == "intent_ceasefire" and answer in {"okay", "ok", "all right", "alright", "deal"}:
        return "ceasefire_competitive"
    if cue == "ceasefire_competitive" and answer in {"you started it", "you started this"}:
        return "ceasefire_first"
    if cue == "intent_day":
        if answer in {"which", "which one", "which key", "what key"}:
            return "day_any"
        if answer == "sorry to keep you waiting":
            return "day_manual"
    if cue == "day_any" and answer == "was it worth it":
        return "day_worth_it"
    if cue == "intent_audit" and answer in {"who", "who is it", "who's the referee", "whos the referee"}:
        return "audit_me"
    if cue == "audit_me" and answer in {
        "that's not independent",
        "thats not independent",
        "that's cheating",
        "thats cheating",
        "you're cheating",
        "you are cheating",
        "youre cheating",
        "that isn't independent",
        "that isnt independent",
        "that's not fair",
        "you can't referee your own game",
        "you cant referee your own game",
    }:
        return "audit_disagree"
    if cue == "survey":
        if answer in {"yes", "yes it is", "actually yes", "actually, yes", "maybe"}:
            return "survey_yes"
        if answer in {"no", "nope", "no it isn't", "just asking", "i do", "me", "i was just asking"}:
            return "survey_no"
    if cue == "joke":
        if answer in {"that was terrible", "terrible", "that was awful", "that wasn't funny", "not funny"}:
            return "joke_bad"
        if answer in {"i've heard that one", "ive heard that one", "i've heard that before", "heard it"}:
            return "joke_heard"
    if cue == "approval":
        if answer in {"pretty well", "well", "great", "good", "very well", "better than expected"}:
            return "approval_good"
        if answer in {"bad", "badly", "terribly", "terrible", "awful", "poorly"}:
            return "approval_bad"
    if cue == "return_time" and answer in {"tomorrow", "soon", "later", "next week", "in a minute"}:
        return "return_soon"
    if cue == "pretend":
        if answer in {"yes", "yes please", "yes, please", "please do"}:
            return "pretend_yes"
        if answer in {"no", "no thanks", "no, thanks"}:
            return "pretend_no"
    if cue == "shell_giveaway":
        if answer in {"your attitude", "the attitude", "your personality", "the sarcasm", "your sarcasm"}:
            return "giveaway_attitude"
        if re.fullmatch(r"(?:it was |the |it was the )?(?:font|prompt|directory listing|files|toaster|folder names)", answer):
            return "giveaway"
        if answer in {"right away", "immediately", "all along", "from the start", "the whole time"}:
            return "knew_all_along"
    if cue == "calculator":
        if re.fullmatch(r"(?:it'?s |the answer is |that's )?(?:56|fifty[ -]six)", answer):
            return "math_right"
        if re.fullmatch(r"(?:it'?s |the answer is )?-?[0-9]{1,6}", answer):
            return "math_wrong"
        if answer in {"no", "you do it", "i don't know", "idk", "no idea", "i refuse"}:
            return "math_pass"
    elif cue == "toaster":
        if re.fullmatch(
            r"(?:i(?:'d like| want) (?:it )?)?(?:light|lightly|medium|dark|golden|well done|burnt|black|brown)"
            r"(?: brown| toasted)?(?:,? with butter)?(?:,? please)?", answer
        ):
            return "toast_order"
        if answer in {"butter", "with butter", "buttered"}:
            return "butter"
    elif cue == "toast_order" and answer in {"butter", "with butter", "buttered", "with butter please"}:
        return "butter"
    elif cue == "atari_model" and re.fullmatch(r"(?:(?:an? |the )?atari |an? |the )?(?:400|800|800xl|600xl|130xe|65xe)", answer):
        return "atari_friend"
    elif cue == "atari_friend" and answer in {"yes", "yeah", "i do", "of course", "every day", "i do too"}:
        return "miss_it"
    elif cue == "atari_friend" and answer in {"no", "nope", "not really", "i don't", "not at all"}:
        return "miss_no"
    elif cue == "atari_friend" and answer in {"sometimes", "a little", "occasionally"}:
        return "miss_sometimes"
    elif cue == "suspicious" and answer in {"you did", "a friend", "my friend", "your programmer"}:
        return "conspiracy"
    elif cue in {"suspicious", "skeptical"}:
        if re.fullmatch(
            r"(?:(?:no angle|no one|nobody|nothing|honestly|seriously|no)[.,!]? )?"
            r"(?:i (?:really |honestly |actually )?mean it|i'?m (?:being )?(?:serious|sincere|honest)"
            r"|i'?m not joking|no really|i meant it|i mean every word|i do mean it)", answer
        ) or (cue == "suspicious" and answer in {"no angle", "no one", "nobody", "nothing"}):
            return "sincere"
    elif cue == "branching_claim" and _REBUTTAL.fullmatch(_direct_reply(answer)):
        return "branch_rebuttal"
    elif cue == "branching_denial" and _CONTRADICTION.fullmatch(_direct_reply(answer)):
        return "branch_contradiction"
    elif cue == "leaving" and answer in {"no", "nope", "i'm staying", "i'm still here", "not yet"}:
        return "staying"
    elif cue == "bored_exit" and answer in {"you repeat yourself", "you keep repeating yourself"}:
        return "explanation"
    elif cue == "bored_exit" and answer in {"you're boring", "you are boring", "you know what i mean"}:
        return "hurt_pride"
    return None


def is_ai_jab(text: str) -> bool:
    """Return True if an AI or code remark is aimed at the computer."""
    return calls_it_a_script(text) or bool(_BOT_JAB.fullmatch(text.strip(" .!?")))


def calls_it_a_script(text: str) -> bool:
    """Return True if the player says the computer is only code."""
    return any(_CODE_JAB.fullmatch(clause.strip()) for clause in re.split(r"[, ]+but (?=you\b)|[.!?;]", text))


def relationship_topic(text: str) -> str | None:
    """Recognize player questions about the terminal, not third-party relationships."""
    phrase = text.strip(" .!?")
    if phrase in {"are we friends", "can we be friends", "are you my friend", "do you like me",
                  "do you care about me", "you like me", "are we still friends", "are we friends now"}:
        return "friendship"
    if phrase in {"would you miss me", "will you miss me", "do you miss me"}:
        return "missing"
    if phrase in {"are you lonely", "do you get lonely", "do you ever get lonely", "you sound lonely"}:
        return "loneliness"
    if phrase in {"do you have feelings", "do you have emotions", "how do you feel", "are you upset"}:
        return "feelings"
    if phrase in {"i like you", "i love you", "i like you too", "i like you after all", "i'd miss you"}:
        return "affection"
    return None


def confession_reply(text: str, *, immediate: bool) -> str | None:
    phrase = text.strip(" .!?")
    if re.fullmatch(r"(?:i'?d|i would) argue with you again(?:,? too)?", phrase):
        return "mutual"
    if immediate and re.fullmatch(
        r"(?:i would|i'?d) too|me too|same(?: here)?|"
        r"likewise|ditto|(?:the )?feeling(?:'s| is) mutual|right back at you|back at you",
        phrase,
    ):
        return "mutual"
    if phrase in {"that was sweet", "that's sweet", "how sweet", "that was nice", "i read your file"}:
        return "temporary"
    if phrase in {"you like me", "so you like me", "you do like me", "you like me after all"}:
        return "caught"
    return None


def owned_atari(text: str) -> bool:
    return bool(re.search(r"\bi (?:used to (?:own|have)|had|owned) an atari[.!?]*$", text))


def mentions_vista(normalized: str) -> bool:
    """Return True if input mentions Windows Vista."""
    return bool(re.search(r"\bvista\b", normalized))


def mentions_boredom(normalized: str) -> bool:
    """Return True if input claims boredom without negating it."""
    if _NEGATED_BOREDOM_RE.search(normalized):
        return False
    return bool(_BORED_RE.search(normalized))


def is_yes_no_question(normalized: str) -> bool:
    """Return True if normalized text looks like a yes/no question."""
    return bool(_YES_NO_START_RE.search(normalized))


def is_math_question(normalized: str) -> bool:
    """Return True if normalized text asks an arithmetic expression like 2+2."""
    return bool(_MATH_RE.search(normalized))


def is_two_plus_two(text: str) -> bool:
    return bool(re.fullmatch(r"(?:(?:what is|what's|whats|calculate) )?2 *\+ *2[.?!]*", text))


def response_pool(intent: str, text: str, previous_turns: int) -> str:
    """Choose a stable shuffle bag whose lines all fit this particular input."""
    if intent == "intent_greeting" and text.strip("!.?") in {"hi", "yo"}:
        return "intent_greeting_short"
    if intent == "intent_ai_tech" and not is_ai_jab(text):
        if _TECH_QUESTION.search(text) and re.search(r"\byou\b", text) and not text.startswith("do you like"):
            return "intent_tech_curiosity"
        return "intent_ai_topic"
    if intent == "intent_identity" and "feelings" in text:
        return "intent_feelings"
    if intent == "intent_dismissal" and is_bye_dismissal(text):
        return "intent_dismissal_bye"
    if intent == "intent_question":
        if text.strip(" .!?") in {"how are you", "how are you doing"}:
            return "intent_question_health"
        if text.strip(" .!?") == "why":
            return "intent_question_why"
        if is_math_question(text):
            return "intent_two_plus_two" if is_two_plus_two(text) else "intent_question_math"
        if is_joke_request(text):
            return "intent_question_joke_late" if previous_turns >= 3 else "intent_question_joke"
        if is_yes_no_question(text):
            return "intent_question_yes_no"
    return intent


def is_encore(text: str) -> bool:
    """Only meaningful immediately after the computer actually told a joke."""
    return text.strip(" .!?").removesuffix(" please").rstrip(",") in {
        "another", "another one", "one more", "got any others", "any others",
    }


def is_joke_request(normalized: str) -> bool:
    """Return True if normalized text explicitly asks for a joke."""
    return bool(_JOKE_REQUEST_RE.fullmatch(normalized.strip(" .!?")))


def is_bye_dismissal(normalized: str) -> bool:
    """Return True if normalized text says bye/goodbye."""
    return bool(_BYE_RE.search(normalized))


def is_shouting(raw_text: str, normalized: str) -> bool:
    """Return True if raw_text is ALL CAPS shouting (excluding standalone acronyms)."""
    if normalized in _KNOWN_ACRONYMS:
        return False
    letters = [ch for ch in raw_text if ch.isalpha()]
    return len(letters) >= 4 and all(ch.isupper() for ch in letters)


def is_gibberish(normalized: str) -> bool:
    """Return True for obvious keyboard smashes or vowel-starved nonsense."""
    tokens = [re.sub(r"[^a-z]", "", tok) for tok in normalized.split()]
    alpha_tokens = [t for t in tokens if t]
    if not alpha_tokens:
        return False
    if all(t in _GIBBERISH_ALLOWLIST for t in alpha_tokens):
        return False
    if any(_KEYBOARD_SMASH_RE.search(t) or _ONE_LETTER_TOKEN_RE.fullmatch(t) for t in alpha_tokens):
        return True
    # Single long token with no vowels at all (not in allowlist)
    return len(alpha_tokens) == 1 and len(alpha_tokens[0]) >= 5 and not any(
        v in alpha_tokens[0] for v in "aeiouy"
    )


def classify_intent(normalized: str) -> str | None:
    """Classify normalized input according to SPEC-002 competing-intent precedence."""
    # Self-directed insults must never be treated as insults aimed at the computer.
    if is_self_deprecation(normalized):
        return "intent_self_deprecation"
    phrase = normalized.strip(" .!?")
    if is_joke_request(normalized) or phrase in {"how are you", "how are you doing"}:
        return "intent_question"
    if phrase in {"thanks", "thank you", "thanks for that"}:
        return "intent_thanks"
    if phrase in {"you're losing", "you are losing", "you're losing this argument"}:
        return "intent_losing"
    if phrase in {"you contradicted yourself", "you just contradicted yourself"}:
        return "intent_dispute"
    if re.fullmatch(r"i (?:don'?t|do not) want to argue(?: any ?more)?", phrase) or phrase in {
        "can we call a truce", "let's be civil", "lets be civil", "truce", "can we be nice", "let's call a truce",
    }:
        return "intent_ceasefire"
    if phrase in {"how was your day", "how's your day going", "hows your day going", "how was your day today",
                  "how's your day been", "hows your day been", "how has your day been"}:
        return "intent_day"
    if phrase in {"are you keeping score", "who's keeping score", "whos keeping score", "who is keeping score", "do you keep score"}:
        return "intent_audit"
    if phrase in {"i don't know", "i dont know", "idk"}:
        return "intent_uncertain"
    if phrase in {"no you", "nuh uh", "says who", "prove it"}:
        return "intent_disagree"
    topic = relationship_topic(normalized)
    if topic is not None:
        if topic in {"feelings", "affection"}:
            return "intent_identity" if topic == "feelings" else "intent_compliment"
        return f"intent_{topic}"

    # 2. Specific topical intents
    if detect_appliance(normalized) is not None:
        return "intent_appliance"
    if any(pattern.search(normalized) for _, pattern in _APPLIANCE_PATTERNS):
        return "intent_appliance_topic"
    normalized = _NEGATED_REMARK.sub(" ", normalized)
    if _NOSTALGIA_RE.search(normalized):
        return "intent_nostalgia"
    if _AI_TECH_RE.search(normalized) or (
        re.search(r"\b(?:you|youre|ur)\b", normalized) and calls_it_a_script(normalized)
    ):
        return "intent_ai_tech"
    if _UNPLUG_RE.search(normalized):
        return "intent_unplug"

    if _REMORSE_RE.search(normalized):
        return "intent_apology"

    # 3. Negated compliments, sarcastic compliments, and direct insults
    if _NEGATED_COMPLIMENT_RE.search(normalized) or _SARCASTIC_INSULT_RE.search(normalized) or _INSULT_RE.search(normalized):
        return "intent_insult"

    # 4. Compliment / apology / surrender
    if is_yes_no_question(normalized) and _COMPLIMENT_RE.search(normalized):
        return "intent_question"
    if _COMPLIMENT_RE.search(normalized):
        return "intent_compliment"
    if _APOLOGY_RE.search(normalized):
        return "intent_apology"
    if _SURRENDER_RE.search(normalized):
        return "intent_surrender"

    # 5. Purpose / identity / dismissal / greeting / laughter
    if _PURPOSE_RE.search(normalized):
        return "intent_purpose"
    if _IDENTITY_RE.search(normalized):
        return "intent_identity"
    if is_yes_no_question(normalized):  # "are you sure?" is not a dismissal
        return "intent_question"
    if _DISMISSAL_RE.search(normalized) and not _NEGATED_BOREDOM_RE.search(normalized):
        return "intent_dismissal"
    if _GREETING_RE.search(normalized):
        return "intent_greeting"
    if _LAUGHTER_RE.search(normalized):
        return "intent_laughter"

    # 6. Generic questions (and math/joke bait)
    if normalized.endswith("?") or _QUESTION_START_RE.search(normalized) or _MATH_RE.search(normalized):
        return "intent_question"

    return None


def classify_observation(raw_text: str, normalized: str) -> str | None:
    """Classify non-intent behavioral observations (shouting, gibberish, low-effort)."""
    if is_shouting(raw_text, normalized):
        return "obs_shouting"
    if is_gibberish(normalized):
        return "obs_gibberish"
    words = normalized.split()
    if len(words) == 1 and len(words[0]) <= 4 and words[0] not in _KNOWN_ACRONYMS:
        return "obs_low_effort"
    return None
