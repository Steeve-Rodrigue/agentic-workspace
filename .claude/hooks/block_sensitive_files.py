#!/usr/bin/env python3
"""PreToolUse hook: deny Read/Edit/Write/NotebookEdit/Bash access to secret files.

Patterns mirror this repo's .gitignore "Secrets & credentials" section so the
hook stays in sync with what the project already treats as sensitive.

The Bash scanner works on the command string, not on what the shell would
actually resolve, so it normalizes a few cheap obfuscations (empty-quote
splitting, `VAR=value` concatenation, `$(echo ...)`/backtick substitution)
before matching. This raises the bar but is not a sandbox: computation done
in another interpreter (`python3 -c ...`, base64, arithmetic, sourcing,
aliases, PATH tricks) can still construct a sensitive filename the scanner
never sees as a literal string. Treat this as defense-in-depth, not a
guarantee — it exists to catch accidental/casual access, not a determined
adversarial prompt.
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
    "*.p12",
    "*.pfx",
    "*.token",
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
_ALLOWLIST_BASENAMES_LOWER = {name.lower() for name in ALLOWLIST_BASENAMES}

# Regex fragments used to spot sensitive filenames inside a Bash command
# string, e.g. `cat .env`, `grep TOKEN .env.production`.
BASH_SCAN_PATTERNS = [
    r"(?<![\w.])\.env(?:\.\w+)?(?![\w])",
    r"(?<![\w.])\.envrc(?![\w])",
    r"[\w./-]*\.pem\b",
    r"[\w./-]*\.key\b",
    r"[\w./-]*\.p12\b",
    r"[\w./-]*\.pfx\b",
    r"[\w./-]*\.token\b",
    r"(?<![\w.])secrets\.json(?![\w])",
    r"(?<![\w.])credentials\.json(?![\w])",
    r"(?<![\w.])secrets\.toml(?![\w])",
    r"(?<![\w./-])id_rsa(?![\w])",
    r"(?<![\w./-])id_ed25519(?![\w])",
    r"(?<![\w./-])id_ecdsa(?![\w])",
    r"(?<![\w./-])id_dsa(?![\w])",
]


def is_sensitive_path(path: str) -> bool:
    # Case-fold before matching: fnmatch is case-sensitive on Linux, but a
    # secrets file named `.ENV` or `SECRETS.JSON` is just as sensitive.
    basename = os.path.basename(path.rstrip("/")).lower()
    if basename in _ALLOWLIST_BASENAMES_LOWER:
        return False
    return any(fnmatch.fnmatchcase(basename, pat.lower()) for pat in SENSITIVE_BASENAME_PATTERNS)


_ECHO_SUBST_RE = re.compile(r"\$\(\s*echo\s+([^)]*)\)|`\s*echo\s+([^`]*)`")
_ASSIGNMENT_RE = re.compile(r"(?<![\w.])([A-Za-z_][A-Za-z0-9_]*)=([^\s;&|]*)")
_VAR_REF_RE = re.compile(r"\$\{(\w+)\}|\$(\w+)")


def _normalize_bash_command(command: str) -> str:
    """Undo cheap obfuscations before pattern matching (see module docstring)."""
    # `cat .$(echo env)` / `` cat .`echo env` `` -> `cat .env`
    normalized = _ECHO_SUBST_RE.sub(lambda m: (m.group(1) or m.group(2) or "").strip(), command)
    # `cat .e''nv` / `cat .e""nv` -> `cat .env`
    normalized = normalized.replace("'", "").replace('"', "")
    # `f=.e; g=nv; cat $f$g` -> `f=.e; g=nv; cat .env`
    assignments = dict(_ASSIGNMENT_RE.findall(normalized))
    if assignments:
        for _ in range(3):  # a handful of passes covers simple var-to-var chains
            expanded = _VAR_REF_RE.sub(
                lambda m: assignments.get(m.group(1) or m.group(2), m.group(0)), normalized
            )
            if expanded == normalized:
                break
            normalized = expanded
    return normalized


def bash_command_hits_sensitive_file(command: str) -> str | None:
    candidates = (command, _normalize_bash_command(command))
    for candidate in candidates:
        for pattern in BASH_SCAN_PATTERNS:
            match = re.search(pattern, candidate)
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

    elif tool_name in ("Grep", "Glob"):
        # `path` targets a specific file/dir to search; Grep's `glob` and Glob's
        # `pattern` are glob strings that can still name a sensitive file directly
        # (e.g. `Grep(path=".env", ...)` or `Glob(pattern="**/*.env")`).
        path_value = tool_input.get("path") or ""
        if path_value and is_sensitive_path(path_value):
            basename = os.path.basename(path_value.rstrip("/"))
            deny(
                f"Blocked by block_sensitive_files hook: '{basename}' "
                "looks like a secrets file. Ask the user to share the specific value "
                "you need instead of reading the file directly."
            )
            return

        glob_value = tool_input.get("pattern" if tool_name == "Glob" else "glob") or ""
        hit = bash_command_hits_sensitive_file(glob_value) if glob_value else None
        if hit:
            deny(
                f"Blocked by block_sensitive_files hook: pattern references '{hit}', "
                "which looks like a secrets file. Ask the user to share the specific "
                "value you need instead of reading the file directly."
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
