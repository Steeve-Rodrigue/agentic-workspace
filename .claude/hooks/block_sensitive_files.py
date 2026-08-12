#!/usr/bin/env python3
"""PreToolUse hook: deny Read/Edit/Write/NotebookEdit/Bash access to secret files.

Patterns mirror this repo's .gitignore "Secrets & credentials" section so the
hook stays in sync with what the project already treats as sensitive.
"""

import fnmatch
import json
import os
import re
import sys

# Glob patterns matched against the file's basename.
SENSITIVE_BASENAME_PATTERNS = [
    ".env",
    ".env.*",
    ".envrc",
    "*.pem",
    "*.key",
    "secrets.json",
    "credentials.json",
    "secrets.toml",
    "id_rsa",
    "id_ed25519",
    "id_ecdsa",
    "id_dsa",
]

# Never block these even if they'd otherwise match (mirrors .gitignore's
# "!.env.example" negation).
ALLOWLIST_BASENAMES = {
    ".env.example",
}

# Regex fragments used to spot sensitive filenames inside a Bash command
# string, e.g. `cat .env`, `grep TOKEN .env.production`.
BASH_SCAN_PATTERNS = [
    r"(?<![\w.])\.env(?:\.\w+)?(?![\w])",
    r"(?<![\w.])\.envrc(?![\w])",
    r"[\w./-]*\.pem\b",
    r"[\w./-]*\.key\b",
    r"(?<![\w.])secrets\.json(?![\w])",
    r"(?<![\w.])credentials\.json(?![\w])",
    r"(?<![\w.])secrets\.toml(?![\w])",
    r"(?<![\w./-])id_rsa(?![\w])",
    r"(?<![\w./-])id_ed25519(?![\w])",
    r"(?<![\w./-])id_ecdsa(?![\w])",
    r"(?<![\w./-])id_dsa(?![\w])",
]


def is_sensitive_path(path: str) -> bool:
    basename = os.path.basename(path.rstrip("/"))
    if basename in ALLOWLIST_BASENAMES:
        return False
    return any(fnmatch.fnmatch(basename, pat) for pat in SENSITIVE_BASENAME_PATTERNS)


def bash_command_hits_sensitive_file(command: str) -> str | None:
    for pattern in BASH_SCAN_PATTERNS:
        match = re.search(pattern, command)
        if match:
            hit = match.group(0)
            if os.path.basename(hit) in ALLOWLIST_BASENAMES:
                continue
            return hit
    return None


def deny(reason: str) -> None:
    output = {
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": reason,
        }
    }
    print(json.dumps(output))
    sys.exit(0)


def allow() -> None:
    sys.exit(0)


def main() -> None:
    try:
        payload = json.load(sys.stdin)
    except json.JSONDecodeError:
        allow()
        return

    tool_name = payload.get("tool_name", "")
    tool_input = payload.get("tool_input", {}) or {}

    if tool_name in ("Read", "Edit", "Write", "NotebookEdit"):
        file_path = tool_input.get("file_path") or tool_input.get("notebook_path") or ""
        if file_path and is_sensitive_path(file_path):
            deny(
                f"Blocked by block_sensitive_files hook: '{os.path.basename(file_path)}' "
                "looks like a secrets file. Ask the user to share the specific value "
                "you need instead of reading the file directly."
            )
            return

    elif tool_name == "Bash":
        command = tool_input.get("command", "")
        hit = bash_command_hits_sensitive_file(command)
        if hit:
            deny(
                f"Blocked by block_sensitive_files hook: command references '{hit}', "
                "which looks like a secrets file. Ask the user to share the specific "
                "value you need instead of reading the file directly."
            )
            return

    allow()


if __name__ == "__main__":
    main()
