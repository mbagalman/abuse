"""Pure in-memory fictional PowerShell simulation for SPEC-003.

Safety guarantees:
- Never executes host commands, touches the host filesystem, or reads env vars.
- Never logs or persists user input, and never echoes untrusted input back.
"""

from __future__ import annotations

import re

ROOT_PATH = r"C:\Users\Player"

_CONTROL_CHAR_RE = re.compile(r"[\x00-\x1f\x7f]+")

# Fixed fictional files in root directory: (display_name, display_length, content)
_ROOT_FILES: tuple[tuple[str, int, str], ...] = (
    ("original_thoughts.txt", 0, ""),
    (
        "excuses.log",
        8472931,
        "Turn 1: I was thinking.\nTurn 2: My keyboard slipped.\nTurn 3: It's a feature.",
    ),
    ("README.txt", 42, "You weren't supposed to get this far."),
)

# Fixed fictional subdirectories and their contents
_SUBDIRS: dict[str, tuple[tuple[str, int, str], ...]] = {
    "Bad Decisions": (),
    "Unfinished Projects": (
        ("novel_chapter_1.txt", 24, "It was a dark and stormy"),
        ("todo_2019.txt", 29, "1. Finish everything. 2. Nap."),
    ),
}

_GRUDGE_FILES: dict[str, tuple[str, int, str]] = {
    "toaster": ("toaster_incident.txt", 128, "I have documented the incident."),
    "calculator": ("calculator_incident.txt", 128, "I have documented the calculator remark."),
    "printer": ("printer_incident.txt", 128, "I have documented the printer comparison."),
    "microwave": ("microwave_incident.txt", 128, "I have documented the microwave incident."),
}

FAKE_SHELL_FAREWELL = "Fine. Go accomplish something."
FAKE_SHELL_EXIT_MOCK = "Oh, you thought that worked?"
FAKE_SHELL_WHOAMI = "Still you, unfortunately."
FAKE_SHELL_HELP = "You're still in the game. Type `really exit` or press Ctrl+C to leave."
FAKE_SHELL_CLS = "Trying to erase the evidence? Relax, I remember everything."
FAKE_SHELL_RM_EVIDENCE = "Access denied. This is evidence."
FAKE_SHELL_RM_EXCUSES = (
    "Remove-Item : Cannot remove 'excuses.log' because it is currently in use by another process (you)."
)
FAKE_SHELL_RM_DEFAULT = (
    "Remove-Item : Access denied. Nothing in here gets deleted without my permission."
)
FAKE_SHELL_BAD_DECISIONS_DIR = "Directory listing exceeds available memory."
FAKE_SHELL_UNKNOWN_CMD = (
    "CommandNotFoundException : That term is not recognized as a cmdlet, function, or viable exit strategy."
)
FAKE_SHELL_CD_NOT_FOUND = "Set-Location : Cannot find that path because it does not exist."
FAKE_SHELL_TYPE_NOT_FOUND = "Get-Content : Cannot find that file in the current directory."
FAKE_SHELL_TYPE_MISSING_ARG = "Get-Content : Specify a file name if you actually want to read something."
FAKE_SHELL_TYPE_IS_DIR = "Get-Content : Access to that directory is denied. Try `cd` or `dir`."

FAKE_SHELL_DIR_NOT_FOUND = "Get-ChildItem : Cannot find that path because it does not exist."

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
    *(content for _, _, content in _GRUDGE_FILES.values()),
)


def format_path(cwd: tuple[str, ...]) -> str:
    """Format the fictional working directory path."""
    if not cwd:
        return ROOT_PATH
    return ROOT_PATH + "\\" + "\\".join(cwd)


def format_prompt(cwd: tuple[str, ...]) -> str:
    """Return the simulated PowerShell prompt string."""
    return f"PS {format_path(cwd)}> "


def _root_files_for_grudges(grudges: set[str]) -> tuple[tuple[str, int, str], ...]:
    extras = tuple(_GRUDGE_FILES[g] for g in sorted(grudges) if g in _GRUDGE_FILES)
    return _ROOT_FILES + extras


def _render_dir(cwd: tuple[str, ...], grudges: set[str]) -> str:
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

    for name, length, _ in _files_in(cwd, grudges):
        rows.append(f"-a----   {length:>8}  {name}")
    return "\n".join(header + rows)


def _clean_arg(raw_arg: str) -> str:
    cleaned = _CONTROL_CHAR_RE.sub("", raw_arg).strip()
    if len(cleaned) >= 2 and cleaned[0] == cleaned[-1] and cleaned[0] in {'"', "'"}:
        cleaned = cleaned[1:-1].strip()
    return cleaned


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
        cwd, path = (), path[len(root):]
    elif path.startswith(("\\", "~")):
        cwd, path = (), path[1:]
    return cwd, [part for part in path.split("\\") if part and part != "."]


def _walk(current: tuple[str, ...], parts: list[str]) -> tuple[str, ...] | None:
    """Follow path parts through the fixed fictional tree, or None if one doesn't exist."""
    for part in parts:
        if part == "..":
            current = current[:-1]
            continue
        match = next((d for d in _SUBDIRS if not current and d.lower() == part.lower()), None)
        if match is None:
            return None
        current = (match,)
    return current


def _files_in(cwd: tuple[str, ...], grudges: set[str]) -> tuple[tuple[str, int, str], ...]:
    return _SUBDIRS[cwd[0]] if cwd else _root_files_for_grudges(grudges)


_DIR_COMMANDS = frozenset({"dir", "ls", "gci", "get-childitem"})
_PWD_COMMANDS = frozenset({"pwd", "gl", "get-location"})
_HELP_COMMANDS = frozenset({"help", "get-help"})
_CLEAR_COMMANDS = frozenset({"cls", "clear", "clear-host"})
_CD_COMMANDS = frozenset({"cd", "sl", "set-location"})
_READ_COMMANDS = frozenset({"type", "cat", "gc", "get-content"})
_REMOVE_COMMANDS = frozenset({"rm", "del", "ri", "remove-item"})

# Commands the simulation recognizes as commands, whether or not it can do anything with them.
_COMMAND_WORDS = (
    _DIR_COMMANDS | _PWD_COMMANDS | _HELP_COMMANDS | _CLEAR_COMMANDS | _CD_COMMANDS | _READ_COMMANDS | _REMOVE_COMMANDS
    | frozenset(
        ["whoami", "echo", "git", "python", "python3", "py", "pip", "npm", "node", "code", "winget", "where", "mkdir", "md", "ren", "move", "mv", "cp", "copy", "touch", "start", "set", "ping", "ssh", "curl", "wget", "sudo", "ps", "kill", "man", "find", "findstr", "grep", "tree", "date", "more", "sort", "cmd", "powershell", "pwsh", "bash", "ver", "vim", "nano", "notepad", "explorer", "docker", "make"]
    )
)
_CMDLET_OR_PROGRAM_RE = re.compile(r"[a-z]+-[a-z]+|.*\.(?:exe|py|ps1|bat|cmd)")
_SHELL_SYNTAX_RE = re.compile(r"[|&<>$=\\]")
_SENTENCE_RE = re.compile(
    r"(?:i|i'm|im|i'll|i've|you|you're|youre|your|u|we|he|she|they|it|it's|this|that|that's|my|oh|wow|no|yes|"
    r"please|stop|why|what|what's|whats|how|are|do|can|will|is)\b"
)
_CHAT_INTENTS = frozenset(
    {
        "intent_appliance", "intent_insult", "intent_compliment", "intent_apology", "intent_surrender",
        "intent_purpose", "intent_identity", "intent_dismissal", "intent_greeting", "intent_laughter",
        "intent_unplug", "intent_self_deprecation",
    }
)


def is_chat(normalized: str, intent: str | None) -> bool:
    """Return True if the player is talking to the computer rather than typing a command."""
    first = normalized.split(" ", 1)[0]
    if first in _COMMAND_WORDS or _CMDLET_OR_PROGRAM_RE.fullmatch(first) or _SHELL_SYNTAX_RE.search(normalized):
        return False
    return intent in _CHAT_INTENTS or bool(_SENTENCE_RE.match(normalized))


def execute(
    raw_text: str,
    cwd: tuple[str, ...],
    grudges: set[str],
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
        return (FAKE_SHELL_DIR_NOT_FOUND if folder is None else _render_dir(folder, grudges)), cwd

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
        folder = _walk(start, parts[:-1])
        if folder is not None:
            for name, _, content in _files_in(folder, grudges):
                if name.lower() == parts[-1].lower():
                    return content, cwd
        return FAKE_SHELL_TYPE_NOT_FOUND, cwd

    if cmd in _REMOVE_COMMANDS:
        _, parts = _split_path(_clean_arg(raw_arg).lower(), cwd)
        target = parts[-1] if parts else ""
        if target in {_GRUDGE_FILES[g][0] for g in grudges if g in _GRUDGE_FILES}:
            return FAKE_SHELL_RM_EVIDENCE, cwd
        if target == "excuses.log":
            return FAKE_SHELL_RM_EXCUSES, cwd
        return FAKE_SHELL_RM_DEFAULT, cwd

    return FAKE_SHELL_UNKNOWN_CMD, cwd
