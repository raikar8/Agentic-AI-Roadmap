"""Claude Code PreToolUse hook: block edits to secrets and your progress file.

Claude Code sends the tool call as JSON on stdin. Exit code 2 blocks the call and shows stderr to Claude;
exit 0 allows it. (Hooks guide: https://code.claude.com/docs/en/hooks-guide.) Pure Python, so it works the same in
PowerShell and Git Bash on Windows.
"""
import json
import sys
from pathlib import PurePath

PROTECTED_NAMES = {".env", "progress.json", "credentials.json", "settings.local.json"}
PROTECTED_SUFFIXES = {".pem", ".key", ".pfx"}
PROTECTED_DIRS = {".git", ".venv"}


def blocked(path: str) -> str | None:
    p = PurePath(path.replace("\\", "/"))
    if p.name in PROTECTED_NAMES or p.name.startswith(".env."):
        return f"{p.name} is protected (secrets or personal progress)."
    if p.suffix.lower() in PROTECTED_SUFFIXES:
        return f"{p.suffix} files are protected (keys/certificates)."
    if PROTECTED_DIRS & set(p.parts):
        return "Files inside .git or .venv are not edited by hand."
    return None


def main() -> int:
    try:
        event = json.load(sys.stdin)
    except json.JSONDecodeError:
        return 0
    ti = event.get("tool_input") or {}
    path = ti.get("file_path") or ti.get("path") or ti.get("notebook_path") or ""
    reason = blocked(path) if path else None
    if reason:
        print(f"Blocked by protect_files hook: {reason} Ask the user to change it themselves.", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
