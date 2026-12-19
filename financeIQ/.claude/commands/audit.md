<!-- .claude/commands/audit.md -->
Review this repo's dependencies, declared in `pyproject.toml` and pinned in `uv.lock`.

For each dependency:
1. Check if there are known vulnerabilities — prefer `uv run pip-audit` if `pip-audit` is
   available; otherwise check the package against the PyPI advisory database / OSV manually.
2. Check if a newer major version exists, compared against the version locked in `uv.lock`.
3. Flag any that are unmaintained (no updates in 12+ months).


Output a markdown table with columns:
| Package | Current | Latest | Vulnerabilities | Status |
