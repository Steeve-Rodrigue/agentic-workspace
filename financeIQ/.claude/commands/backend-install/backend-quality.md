---
description: Configure ruff and pre-commit hooks (step 4 of 6)
argument-hint: ""
---
<!-- .claude/commands/backend-quality.md -->
Configure linting, formatting, and pre-commit hooks. This is step 4 of the `backend-*` scaffolding family.

## Prerequisite

Assumes `/backend-init` has already run: `ruff`, `pre-commit`, and `pytest` are installed as dev dependencies. If not, stop and tell the user to run `/backend-init` first.

## Steps

1. Add to `pyproject.toml` (merge with any existing `[tool.ruff]` section rather than duplicating it):
   ```toml
   [tool.ruff]
   line-length = 100
   target-version = "py312"
   src = ["app", "tests"]

   [tool.ruff.lint]
   select = ["E", "F", "W", "I", "UP", "B", "C4", "SIM", "ASYNC", "RUF"]

   [tool.ruff.lint.isort]
   known-first-party = ["app"]

   [tool.ruff.format]
   quote-style = "double"
   docstring-code-format = true
   ```

2. Write `.pre-commit-config.yaml`:
   ```yaml
   repos:
     - repo: https://github.com/pre-commit/pre-commit-hooks
       rev: v4.6.0
       hooks:
         - id: trailing-whitespace
         - id: end-of-file-fixer
         - id: check-yaml
         - id: check-toml
         - id: check-added-large-files

     - repo: https://github.com/astral-sh/ruff-pre-commit
       rev: v0.6.9
       hooks:
         - id: ruff
           args: [--fix]
         - id: ruff-format

     - repo: local
       hooks:
         - id: pytest
           name: pytest
           entry: uv run pytest
           language: system
           pass_filenames: false
           always_run: true
   ```
   Check the pinned `rev` versions against what's actually current if you have a way to verify — pin to the latest stable tag rather than blindly reusing the versions above if a newer one is readily confirmable.

3. Run `uv run pre-commit install` so the git hook is actually active, not just configured.

## Do NOT

- Do not run `git commit` yourself, even to "test" the hook — that's the user's call.
- Do not silently drop an existing `[tool.ruff]` config the user already customized — merge, and flag any conflicting settings instead of overwriting them.

## Verification

Run and report pass/fail for each:
```bash
uv run ruff check .
uv run ruff format --check .
uv run pre-commit run --all-files
```
Note that `pre-commit run --all-files` may reformat files on first run (that's expected and correct) — re-run once and confirm it's clean the second time.

## Next step

Tell the user to run `/backend-docker` next.
