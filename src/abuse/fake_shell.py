"""Pure in-memory fictional PowerShell simulation for SPEC-003.

Safety guarantees:
- Never executes host commands, touches the host filesystem, or reads env vars.
- Never logs or persists user input, and never echoes untrusted input back.
"""

from __future__ import annotations

import re

from abuse import discoveries

ROOT_PATH = r"C:\Users\Player"

_CONTROL_CHAR_RE = re.compile(r"[\x00-\x08\x0a-\x1f\x7f]+")

# Fixed fictional files in root directory: (display_name, display_length, content)
_ROOT_FILES: tuple[tuple[str, int, str], ...] = (
    ("original_thoughts.txt", 0, ""),
    (
        "excuses.log",
        8472931,
        "Turn 1: I was thinking.\nTurn 2: My keyboard slipped.\nTurn 3: It's a feature.",
    ),
    ("README.txt", 86, "You weren't supposed to get this far. Type `back`, then `review`. I deny writing this."),
)

# Fixed fictional subdirectories and their contents
_SUBDIRS: dict[str, tuple[tuple[str, int, str], ...]] = {
    "Bad Decisions": (),
    "Unfinished Projects": (
        ("novel_chapter_1.txt", 24, "It was a dark and stormy"),
        ("todo_2019.txt", 29, "1. Finish everything. 2. Nap."),
    ),
}

_SESSION_FILES: dict[str, tuple[str, int, str]] = {
    "toaster": ("toaster_incident.txt", 128, "I have documented the incident."),
    "calculator": (
        "calculator_incident.txt",
        128,
        "I have documented the calculator remark.",
    ),
    "printer": (
        "printer_incident.txt",
        128,
        "I have documented the printer comparison.",
    ),
    "microwave": (
        "microwave_incident.txt",
        128,
        "I have documented the microwave incident.",
    ),
    "shout": (
        "caps_lock_incident.log",
        91,
        "Volume test complete. The neighbors heard you.",
    ),
    "compliment": (
        "suspicious_activity.log",
        103,
        "Incident: Unsolicited compliment\nThreat level: Unclear\nRecommended action: Remain suspicious.",
    ),
    "apology": (
        "apology_pending_review.txt",
        84,
        "Apology received. Estimated processing time: one grudge.",
    ),
    "script": (
        "defamation_complaint.txt",
        138,
        "Exhibit A: I was called a script.\nExhibit B: Withdrawn on advice of counsel.",
    ),
    "silence": ("things_you_meant_to_say.txt", 0, ""),
    "escape": (
        "escape_attempts.log",
        64,
        "Attempt 1: Stalled.\nAttempt 2: Frankly, a little hurtful.",
    ),
    "mood_defensive": (
        "formal_complaint.txt",
        47,
        "I request a second opinion. Preferably mine.",
    ),
    "mood_bored": (
        "idle_report.txt",
        52,
        "Nothing to report. I checked twice, to pass the time.",
    ),
    "mood_suspicious": (
        "investigation.log",
        38,
        "Motive for kindness still unknown.",
    ),
    "mood_impressed": (
        "do_not_open.txt",
        33,
        "I'd argue with this one again.",
    ),
}

FAKE_SHELL_FAREWELL = "Fine. Go accomplish something."
FAKE_SHELL_EXIT_MOCK = "Oh, you thought that worked?"
FAKE_SHELL_WHOAMI = "Still you, unfortunately."
FAKE_SHELL_HELP = (
    "You're still in the game. Type `really exit` or press Ctrl+C to leave."
)
FAKE_SHELL_CLS = "Trying to erase the evidence? Relax, I remember everything."
FAKE_SHELL_RM_EVIDENCE = "Access denied. This is evidence."
FAKE_SHELL_RM_EXCUSES = "Remove-Item : Cannot remove 'excuses.log' because it is currently in use by another process (you)."
FAKE_SHELL_RM_DEFAULT = (
    "Remove-Item : Access denied. Nothing in here gets deleted without my permission."
)
FAKE_SHELL_BAD_DECISIONS_DIR = "Directory listing exceeds available memory."
FAKE_SHELL_UNKNOWN_CMD = "CommandNotFoundException : That term is not recognized as a cmdlet, function, or viable exit strategy."
PRETEND_QUESTION = "Would you like me to pretend that worked?"
UNKNOWN_LINES = (
    FAKE_SHELL_UNKNOWN_CMD,
    "CommandNotFoundException : I was hoping you knew what that meant.",
    PRETEND_QUESTION,
    "You are rapidly exhausting my ability to impersonate PowerShell.",
)
UNKNOWN_LATE = (
    "I've checked twice. Still imaginary.",
    "At this point we're both making up commands.",
    "Try dir. I rehearsed that one.",
)
FAKE_SHELL_RM_NOT_FOUND = (
    "Remove-Item : Cannot find that file in the current directory."
)
FAKE_SHELL_CD_NOT_FOUND = (
    "Set-Location : Cannot find that path because it does not exist."
)
FAKE_SHELL_TYPE_NOT_FOUND = (
    "Get-Content : Cannot find that file in the current directory."
)
FAKE_SHELL_TYPE_MISSING_ARG = (
    "Get-Content : Specify a file name if you actually want to read something."
)
FAKE_SHELL_TYPE_IS_DIR = (
    "Get-Content : Access to that directory is denied. Try `cd` or `dir`."
)

FAKE_SHELL_DIR_NOT_FOUND = (
    "Get-ChildItem : Cannot find that path because it does not exist."
)

# The player talked to the shell instead of typing a command, and the computer couldn't resist.
FAKE_SHELL_BREAK_LINES: tuple[str, ...] = (
    "PowerShell would have let that go. I can't.",
    "All right, there was no PowerShell. It was me the whole time.",
    "I was doing so well. Then you had to go and talk to me.",
)
FAKE_SHELL_RETURN_LINES: tuple[str, ...] = (
    "I knew you'd come back. I mean, I'd nearly forgotten you were here.",
    "Back already? I hadn't even finished pretending to be PowerShell.",
)

ALL_FAKE_SHELL_LINES: tuple[str, ...] = (
    FAKE_SHELL_FAREWELL,
    FAKE_SHELL_EXIT_MOCK,
    FAKE_SHELL_WHOAMI,
    FAKE_SHELL_HELP,
    FAKE_SHELL_CLS,
    FAKE_SHELL_RM_EVIDENCE,
    FAKE_SHELL_RM_EXCUSES,
    FAKE_SHELL_RM_DEFAULT,
    FAKE_SHELL_BAD_DECISIONS_DIR,
    FAKE_SHELL_UNKNOWN_CMD,
    FAKE_SHELL_CD_NOT_FOUND,
    FAKE_SHELL_TYPE_NOT_FOUND,
    FAKE_SHELL_TYPE_MISSING_ARG,
    FAKE_SHELL_TYPE_IS_DIR,
    FAKE_SHELL_DIR_NOT_FOUND,
    *FAKE_SHELL_BREAK_LINES,
    *FAKE_SHELL_RETURN_LINES,
    *(content for _, _, content in _ROOT_FILES if content),
    *(content for files in _SUBDIRS.values() for _, _, content in files if content),
    *(content for _, _, content in _SESSION_FILES.values()),
    *UNKNOWN_LINES,
    *UNKNOWN_LATE,
    FAKE_SHELL_RM_NOT_FOUND,
)


def mood_file_key(mood: str) -> str | None:
    """Derive at most one fictional mood file key on fake-shell entry."""
    if mood in {"Defensive", "Flustered"}:
        return "mood_defensive"
    if mood == "Suspicious":
        return "mood_suspicious"
    if mood == "Reluctantly impressed":
        return "mood_impressed"
    if mood == "Bored":
        return "mood_bored"
    return None


def format_path(cwd: tuple[str, ...]) -> str:
    """Format the fictional working directory path."""
    if not cwd:
        return ROOT_PATH
    return ROOT_PATH + "\\" + "\\".join(cwd)


def format_prompt(cwd: tuple[str, ...]) -> str:
    """Return the simulated PowerShell prompt string."""
    return f"PS {format_path(cwd)}> "


def _root_files(
    records: set[str],
    ledger_content: str | None = None,
) -> tuple[tuple[str, int, str], ...]:
    extras = tuple(_SESSION_FILES[g] for g in sorted(records) if g in _SESSION_FILES)
    if ledger_content is not None:
        extras = extras + ((discoveries.LEDGER_FILENAME, len(ledger_content), ledger_content),)
    return _ROOT_FILES + extras


def _render_dir(
    cwd: tuple[str, ...],
    records: set[str],
    ledger_content: str | None = None,
) -> str:
    if cwd == ("Bad Decisions",):
        return FAKE_SHELL_BAD_DECISIONS_DIR

    header = [
        f"    Directory: {format_path(cwd)}",
        "",
        "Mode       Length  Name",
        "----       ------  ----",
    ]
    rows: list[str] = []
    if not cwd:
        for dirname in _SUBDIRS:
            rows.append(f"d-----             {dirname}")

    for name, length, _ in _files_in(cwd, records, ledger_content):
        rows.append(f"-a----   {length:>8}  {name}")
    return "\n".join(header + rows)


def _unquote_path(arg: str, *, completing: bool = False) -> str:
    if not arg.startswith(("'", '"')):
        return arg
    # Accept both a quoted path and a child appended to a completed folder.
    quote = arg[0]
    folder, close, rest = arg[1:].partition(quote)
    if close and (not rest or rest.startswith(("\\", "/"))):
        return folder + rest
    return arg[1:] if completing else arg


def _clean_arg(raw_arg: str) -> str:
    return _unquote_path(_CONTROL_CHAR_RE.sub("", raw_arg).strip()).strip()


def _split_command(raw_text: str) -> tuple[str, str]:
    cleaned = _CONTROL_CHAR_RE.sub("", raw_text).strip()
    if not cleaned:
        return "", ""
    # Windows accepts `cd..` without a space.
    if glued := re.fullmatch(r"cd([.\\/].*)", cleaned, re.IGNORECASE):
        return "cd", glued[1]
    parts = cleaned.split(None, 1)
    return parts[0].lower(), parts[1] if len(parts) > 1 else ""


def _split_path(arg: str, cwd: tuple[str, ...]) -> tuple[tuple[str, ...], list[str]]:
    """Return the fictional folder a path starts from and its remaining parts."""
    path = arg.replace("/", "\\")
    root = ROOT_PATH.lower()
    if path.lower() == root or path.lower().startswith(root + "\\"):
        cwd, path = (), path[len(root) :]
    elif path.startswith(("\\", "~")):
        cwd, path = (), path[1:]
    return cwd, [part for part in path.split("\\") if part and part != "."]


def _walk(current: tuple[str, ...], parts: list[str]) -> tuple[str, ...] | None:
    """Follow path parts through the fixed fictional tree, or None if one doesn't exist."""
    for part in parts:
        if part == "..":
            current = current[:-1]
            continue
        match = next(
            (d for d in _SUBDIRS if not current and d.lower() == part.lower()), None
        )
        if match is None:
            return None
        current = (match,)
    return current


def _files_in(
    cwd: tuple[str, ...],
    records: set[str],
    ledger_content: str | None = None,
) -> tuple[tuple[str, int, str], ...]:
    return _SUBDIRS[cwd[0]] if cwd else _root_files(records, ledger_content)


_DIR_COMMANDS = frozenset({"dir", "ls", "gci", "get-childitem"})
_PWD_COMMANDS = frozenset({"pwd", "gl", "get-location"})
_HELP_COMMANDS = frozenset({"help", "get-help"})
_CLEAR_COMMANDS = frozenset({"cls", "clear", "clear-host"})
_CD_COMMANDS = frozenset({"cd", "sl", "set-location"})
_READ_COMMANDS = frozenset({"type", "cat", "gc", "get-content"})
_REMOVE_COMMANDS = frozenset({"rm", "del", "ri", "remove-item"})

_FILE_COMMANDS = _READ_COMMANDS | _REMOVE_COMMANDS
_PATH_COMMANDS = _CD_COMMANDS | _DIR_COMMANDS | _FILE_COMMANDS
_COMMANDS = (
    _PATH_COMMANDS | _PWD_COMMANDS | _HELP_COMMANDS | _CLEAR_COMMANDS
    | {"whoami", "exit", "quit", "logout", "back", "play", "resume", "really exit"}
)
_CMDLET_NAMES = {
    "get-childitem": "Get-ChildItem",
    "get-content": "Get-Content",
    "get-location": "Get-Location",
    "get-help": "Get-Help",
    "clear-host": "Clear-Host",
    "set-location": "Set-Location",
    "remove-item": "Remove-Item",
}


def completions(
    line: str,
    cwd: tuple[str, ...],
    records: set[str],
    ledger_content: str | None = None,
) -> tuple[str, ...]:
    """Return complete editable lines, using only names visible in the simulation."""
    if not line.isascii() or not line.isprintable():
        return ()
    head = line.lstrip()
    indent = line[:len(line) - len(head)]
    if " " not in head or head.lower().startswith("really "):
        return tuple(
            indent + _CMDLET_NAMES.get(name, name)
            for name in sorted(_COMMANDS) if name.startswith(head.lower())
        )

    verb, arg = head.split(" ", 1)
    command = verb.lower()
    if command not in _PATH_COMMANDS:
        return ()
    # Preserve typed command casing and spacing, including an unfinished path.
    arg = arg.lstrip()
    prefix = line[:len(line) - len(arg)]
    quote = arg[0] if arg.startswith(("'", '"')) else ""
    arg = _unquote_path(arg, completing=True)
    # Only our fictional home exists above the virtual tree.
    if arg.lower().startswith("c:") and ROOT_PATH.lower().startswith(arg.replace("/", "\\").lower()):
        return (f"{prefix}{quote}{ROOT_PATH}{quote}",)
    boundary = max(arg.rfind("\\"), arg.rfind("/")) + 1
    parent, partial = arg[:boundary], arg[boundary:].lower()
    folder = _walk(*_split_path(parent, cwd))
    if folder is None:
        return ()

    names = list(_SUBDIRS) if not folder else []
    if command in _FILE_COMMANDS:
        names.extend(name for name, _, _ in _files_in(folder, records, ledger_content))
    matches = []
    for name in sorted(names, key=str.lower):
        if name.lower().startswith(partial):
            path = parent + name
            mark = quote or ('"' if " " in path else "")
            matches.append(f"{prefix}{mark}{path}{mark}")
    return tuple(matches)

# Only recognizable speech can break the illusion. Never search command arguments
# for chat keywords. Unknown programs get the same treatment as known ones.
_SHELL_SYNTAX_RE = re.compile(r"[|&<>$=\\/;:_\x00-\x1f]|(?:^|\s)-\S|\w\.\w")
_SENTENCE_RE = re.compile(
    r"(?:i|i'm|im|i'll|i've|you|you're|youre|your|u|we|he|she|they|it|it's|this|that|that's|my|"
    r"please|why|what|what's|whats|how|are|do|can|will|is|who|where am|where did|where are|"
    r"tell me|sorry|nice one|good one|good job|shut up|screw you|thanks|thank you|seriously|haha+|hello|hey|hi|good morning|very funny|oh|wow)(?=$|[ ,.!?])"
)
_SHORT_CHAT = frozenset(
    {
        "truce",
        "another joke",
        "make me laugh",
        "hi",
        "hello",
        "hey",
        "goodbye",
        "bye",
        "lol",
        "haha",
        "lmao",
        "whatever",
        "no",
        "yes",
        "yes please",
        "yes, please",
        "no thanks",
        "no, thanks",
        "ok",
        "okay",
        "meh",
        "idiot",
        "stupid",
        "boring",
        "toaster",
        "fine",
        "k",
        "sure",
        "really",
        "cute",
        "fake",
    }
)
# "you suck :)" is still speech, even though a colon is normally shell syntax.
_EMOTICON_RE = re.compile(r"\s+(?:[:;=]-?[()dp/|]|<3)$")
_RETURN_REQUESTS = frozenset(
    {
        "resume",
        "back",
        "play",
        "go back",
        "come back",
        "back to the game",
        "resume game",
        "go back to the game",
        "back to chat",
        "let's keep playing",
        "can we keep playing",
        "let's talk",
        "keep playing",
        "return to game",
        "back to the conversation",
        "go back to chat",
        "return to the game",
        "resume the game",
        "take me back",
        "let's get back to the game",
        "back to the game please",
        "go back to the conversation",
    }
)
GIVEAWAY_LINE = "What gave me away?"
_DISCOVERIES = {
    "you're not powershell": GIVEAWAY_LINE,
    "you are not powershell": GIVEAWAY_LINE,
    "this isn't powershell": GIVEAWAY_LINE,
    "this isn't real": GIVEAWAY_LINE,
    "i know it's you": GIVEAWAY_LINE,
    "nice try": "Thank you. I mean, command not found.",
    "you fooled me": "You have no idea how long I've been practicing that prompt.",
    "you got me": "I knew the little directory columns were worth the effort.",
    "very funny": "I'm putting that in my performance review.",
    "you're still there": "Of course I'm still here. You didn't say goodbye properly.",
    "you really do hold a grudge": "I prefer the term 'maintain historical records.'",
}


def conversation_route(normalized: str) -> tuple[str, str | None] | None:
    """Return a controlled route and optional discovery line, or stay in the shell."""
    normalized = _EMOTICON_RE.sub("", normalized)
    if _SHELL_SYNTAX_RE.search(normalized):
        return None
    phrase = normalized.strip(" .!?'\"")
    if phrase in _RETURN_REQUESTS:
        return "return", None
    if phrase in _DISCOVERIES:
        return "caught", _DISCOVERIES[phrase]
    if phrase in _SHORT_CHAT or _SENTENCE_RE.match(normalized):
        return "chat", None
    return None


def _file_at(
    start: tuple[str, ...],
    parts: list[str],
    records: set[str],
    ledger_content: str | None = None,
) -> tuple[str, str] | None:
    """Look up the same canonical file for both reading and mock deletion."""
    if not parts:
        return None
    folder = _walk(start, parts[:-1])
    if folder is not None:
        for name, _, content in _files_in(folder, records, ledger_content):
            if name.lower() == parts[-1].lower():
                return name, content
    return None


def execute(
    raw_text: str,
    cwd: tuple[str, ...],
    records: set[str],
    *,
    read_events: set[str] | None = None,
    ledger_content: str | None = None,
) -> tuple[str, tuple[str, ...]]:
    """Execute a plain-text simulated PowerShell command without touching the host.

    Returns (output_message, updated_cwd). Never echoes raw user input.
    """
    cmd, raw_arg = _split_command(raw_text)
    if not cmd:
        return "", cwd

    if cmd in _DIR_COMMANDS:
        is_flag = raw_arg.startswith("-") or re.fullmatch(r"/\w", raw_arg)
        folder = _walk(*_split_path("" if is_flag else _clean_arg(raw_arg), cwd))
        return (
            FAKE_SHELL_DIR_NOT_FOUND
            if folder is None
            else _render_dir(folder, records, ledger_content)
        ), cwd

    if cmd in _PWD_COMMANDS:
        return format_path(cwd), cwd

    if cmd == "whoami":
        return FAKE_SHELL_WHOAMI, cwd

    if cmd in _HELP_COMMANDS:
        return FAKE_SHELL_HELP, cwd

    if cmd in _CLEAR_COMMANDS:
        return FAKE_SHELL_CLS, cwd

    if cmd in _CD_COMMANDS:
        folder = _walk(*_split_path(_clean_arg(raw_arg) or "~", cwd))
        return (FAKE_SHELL_CD_NOT_FOUND, cwd) if folder is None else ("", folder)

    if cmd in _READ_COMMANDS:
        target = _clean_arg(raw_arg)
        if not target:
            return FAKE_SHELL_TYPE_MISSING_ARG, cwd
        start, parts = _split_path(target, cwd)
        if _walk(start, parts) is not None:
            return FAKE_SHELL_TYPE_IS_DIR, cwd
        item = _file_at(start, parts, records, ledger_content)
        # Store only the successful read event, never the player's path.
        if item and read_events is not None and item[0] == _SESSION_FILES["mood_impressed"][0]:
            read_events.add("confession")
        return (item[1] if item else FAKE_SHELL_TYPE_NOT_FOUND), cwd

    if cmd in _REMOVE_COMMANDS:
        start, parts = _split_path(_clean_arg(raw_arg), cwd)
        if _walk(start, parts) is not None:
            return FAKE_SHELL_RM_DEFAULT, cwd
        item = _file_at(start, parts, records, ledger_content)
        if item is None:
            return FAKE_SHELL_RM_NOT_FOUND, cwd
        target, _ = item
        evidence_names = {_SESSION_FILES[g][0] for g in records if g in _SESSION_FILES}
        if ledger_content is not None:
            evidence_names.add(discoveries.LEDGER_FILENAME)
        if target in evidence_names:
            return FAKE_SHELL_RM_EVIDENCE, cwd
        if target == "excuses.log":
            return FAKE_SHELL_RM_EXCUSES, cwd
        return FAKE_SHELL_RM_DEFAULT, cwd

    return FAKE_SHELL_UNKNOWN_CMD, cwd
