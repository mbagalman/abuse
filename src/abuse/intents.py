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
_CLAUSE_SPLIT_RE = re.compile(r"\b(?:but|however|though|although|yet)\b|[,;.!?]+")

_INTENSIFIERS = r"(?:(?:just|so|such|really|very|completely|totally|literally|always|kind\s+of|a|an|the)\s+)*"

_DISTRESS_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(r"\b(?:kill|hurt|harm|hang)(?:ing)?\s+my\s?self\b|\bcutting\s+my\s?self\b|\bkms\b"),
    re.compile(r"\bshoot(?:ing)?\s+my\s?self\b(?!\s+in\s+the\s+foot)"),
    re.compile(r"\bsuicid(?:e|al)\b|\bself[\s-]?harm(?:ing)?\b"),
    re.compile(r"\b(?:end(?:ing)?|tak(?:e|ing))\s+my\s+(?:own\s+)?life\b|\bend(?:ing)?\s+it\s+all\b"),
    re.compile(r"\b(?:want\s+to|wanna)\s+(?:die|be\s+dead)\b"),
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
    re.compile(rf"\b(?:im|i\s+am|i\s+feel|feeling)\s+{_INTENSIFIERS}(?:worthless|hopeless|burden|failure|depressed)\b"),
    re.compile(rf"\bi\s+feel\s+(?:like\s+)?{_INTENSIFIERS}(?:useless|pathetic|broken)\b"),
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
    r"(?:stupid|idiot|moron|dumb|dumbass|useless|pathetic|loser|trash|garbage|lame|annoying|broken|terrible|awful|worst)\b"
)

_EXIT_HELP_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(r"\bhow\s+(?:do\s+i|to|can\s+i)\s+(?:actually\s+)?(?:exit|quit|leave|get\s+out|escape)\b"),
    re.compile(r"\bhow\s+(?:do\s+i|to|can\s+i)\s+(?:actually\s+)?(?:close|stop)\s+(?:this|the\s+game|the\s+app|the\s+program|playing)\b"),
    re.compile(r"\b(?:please\s+|seriously[,\s]+)?let\s+me\s+out\b"),
)

_APPLIANCE_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("toaster", re.compile(r"\btoasters?\b")),
    ("calculator", re.compile(r"\bcalculators?\b")),
    ("printer", re.compile(r"\bprinters?\b")),
    ("microwave", re.compile(r"\bmicrowaves?\b")),
)

_NOSTALGIA_RE = re.compile(r"\b(atari|1981|basic|cassette|windows\s+vista|vista|windows\s+me)\b")
_AI_TECH_RE = re.compile(
    r"\b(python|script|if[\s-]?statements?|chatbot|chat\s+bot|artificial\s+intelligence|"
    r"ai|llm|gpt|del\s+abuse|import\s+abuse|source\s+code|algorithm)\b"
)
_UNPLUG_RE = re.compile(
    r"\b(unplug|turn\s+you\s+off|shut\s+you\s+down|power\s+you\s+off|pull\s+the\s+plug|"
    r"delete\s+you|uninstall\s+you)\b"
)

_NEGATED_COMPLIMENT_RE = re.compile(
    r"\b(?:not|never|hardly|barely)\s+(?:very\s+|that\s+|even\s+)?(?:funny|smart|clever|good|impressive|helpful|cool)\b"
)
_SARCASTIC_INSULT_RE = re.compile(
    r"\b(?:funny\s+looking|like\s+how\s+(?:stupid|dumb|bad|useless)|think\s+you'?re\s+so\s+smart)\b"
)
_INSULT_RE = re.compile(
    r"\b(stupid|idiot|moron|dumb|dumbass|sucks?|suk|obsolete|useless|worthless|junk|trash|"
    r"garbage|pathetic|annoying|lame|rude|jerk|loser|broken|terrible|awful|worst|shut\s+up)\b"
)

_COMPLIMENT_RE = re.compile(
    r"\b(funny|hilarious|smart|clever|genius|good\s+job|great\s+job|nice\s+one|"
    r"i\s+like\s+you|love\s+you|impressive|brilliant|well\s+played|awesome|respect)\b"
)
_APOLOGY_RE = re.compile(
    r"\b(sorry|my\s+bad|apologize|apologies|forgive\s+me|didn't\s+mean\s+it|did\s+not\s+mean\s+it)\b"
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
_NEGATED_BOREDOM_RE = re.compile(r"\b(?:not|never|hardly)\s+(?:bored|boring)\b")
_BORED_RE = re.compile(r"\b(bored|boring)\b")
_DISMISSAL_RE = re.compile(r"\b(whatever|boring|bored|ok|okay|k|meh|sure|fine|idc|don't\s+care|bye|goodbye)\b")
_GREETING_RE = re.compile(r"\b(hi|hello|hey|howdy|yo|sup|good\s+morning|good\s+afternoon|good\s+evening|greetings)\b")
_LAUGHTER_RE = re.compile(r"\b(lol|lmao|lmfao|rofl|haha+|hehe+|hoho+)\b")

_QUESTION_START_RE = re.compile(r"^(why|what'?s?|whats|how|when|where|who|can\s+you|do\s+you|are\s+you|is\s+it|will\s+you|have\s+you)\b")
_YES_NO_START_RE = re.compile(r"^(are\s+you|do\s+you|can\s+you|will\s+you|have\s+you|is\s+it|is\s+that|did\s+you)\b")
_MATH_RE = re.compile(r"\b\d+\s*[\+\-\*\/]\s*\d+\b")
_JOKE_REQUEST_RE = re.compile(r"\btell\s+me\s+a\s+joke\b")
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
_KEYBOARD_SMASH_RE = re.compile(r"(asdf|sdfg|dfgh|fghj|ghjk|hjkl|qwer|wert|erty|zxcv|xcvb)")
_REPEAT_CHAR_RE = re.compile(r"(.)\1{4,}")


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


def detect_appliance(normalized: str) -> str | None:
    """Return a controlled appliance category name if present, else None."""
    for name, pattern in _APPLIANCE_PATTERNS:
        if pattern.search(normalized):
            return name
    return None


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


def is_joke_request(normalized: str) -> bool:
    """Return True if normalized text explicitly asks for a joke."""
    return bool(_JOKE_REQUEST_RE.search(normalized))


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
    if _KEYBOARD_SMASH_RE.search(normalized) or _REPEAT_CHAR_RE.search(normalized):
        return True
    # Single long token with no vowels at all (not in allowlist)
    if len(alpha_tokens) == 1 and len(alpha_tokens[0]) >= 5:
        if not any(v in alpha_tokens[0] for v in "aeiouy"):
            return True
    return False


def classify_intent(normalized: str) -> str | None:
    """Classify normalized input according to SPEC-002 competing-intent precedence."""
    # Self-directed insults must never be treated as insults aimed at the computer.
    if is_self_deprecation(normalized):
        return "intent_self_deprecation"

    # 2. Specific topical intents
    if detect_appliance(normalized) is not None:
        return "intent_appliance"
    if _NOSTALGIA_RE.search(normalized):
        return "intent_nostalgia"
    if _AI_TECH_RE.search(normalized):
        return "intent_ai_tech"
    if _UNPLUG_RE.search(normalized):
        return "intent_unplug"

    # 3. Negated compliments, sarcastic compliments, and direct insults
    if _NEGATED_COMPLIMENT_RE.search(normalized) or _SARCASTIC_INSULT_RE.search(normalized) or _INSULT_RE.search(normalized):
        return "intent_insult"

    # 4. Compliment / apology / surrender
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
    if _DISMISSAL_RE.search(normalized) and not _NEGATED_BOREDOM_RE.search(normalized):
        return "intent_dismissal"
    if _GREETING_RE.search(normalized):
        return "intent_greeting"
    if _LAUGHTER_RE.search(normalized):
        return "intent_laughter"

    # 6. Generic questions (and math/joke bait)
    if normalized.endswith("?") or _QUESTION_START_RE.search(normalized) or _MATH_RE.search(normalized) or _JOKE_REQUEST_RE.search(normalized):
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
