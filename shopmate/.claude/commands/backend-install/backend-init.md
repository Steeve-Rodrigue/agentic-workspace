---
description: Initialize a uv-managed FastAPI + Postgres backend project (step 1 of 6)
argument-hint: "[project-name]"
---
<!-- .claude/commands/backend-init.md -->
Initialize a new Python backend project with `uv`, FastAPI, and an async Postgres stack. This is step 1 of the `backend-*` scaffolding family (`init` → `structure` → `health` → `quality` → `docker` → `ci`). This command is generic — it must not assume anything specific to the current repo (no project-specific naming, domain model, or existing spec/roadmap files).

## Before making any changes

1. Determine the project name: use `$ARGUMENTS` if given, otherwise derive it from the current directory's name (lowercase, hyphens to underscores as needed for a valid Python package name).
2. Check whether `pyproject.toml` already exists in the current directory.
   - If it does, do NOT run `uv init` — assume the project is already initialized and skip to step 2 below (adding dependencies), unless the existing `pyproject.toml` already has these dependencies, in which case say so and stop.
   - If it doesn't, run `uv init --help` (read-only) to confirm current flag behavior, then run `uv init` in place with flags that avoid overwriting any existing `README.md`, `LICENSE`, or `.gitignore` in this directory (e.g. `--no-readme`, and do not pass `--vcs` if `.git` already exists). If you can't confirm it's safe against the files actually present, stop and ask the user instead of guessing.
3. Note: `uv init` and `uv add --dev` may not be in this project's `.claude/settings.json` Bash allowlist yet — expect a one-time approval prompt, which is expected. Do not edit `.claude/settings.json` yourself to add it.

## Steps

1. Add runtime dependencies:
   ```bash
   uv add fastapi "uvicorn[standard]" structlog pydantic-settings python-dotenv "sqlalchemy[asyncio]" alembic "psycopg[binary,pool]"
   ```
   Note on driver choice: `psycopg[binary,pool]` (psycopg3) supports both the FastAPI async engine and Alembic migrations from a single package — always use the `postgresql+psycopg://` URL prefix explicitly (never a bare `postgresql://`, which resolves to the psycopg2 dialect if that's ever installed, silently breaking async). `sqlalchemy[asyncio]` is requested explicitly so `greenlet` is a declared dependency, not an incidental one.

2. Add dev dependencies:
   ```bash
   uv add --dev pytest pytest-cov pytest-asyncio httpx ruff pre-commit
   ```

3. Ensure `.python-version` pins `3.11` (or newer if the user has specified a different target — ask if unclear). Set it if `uv init` didn't already.

4. Confirm `.gitignore` covers `.venv/`, `__pycache__/`, `.env`, `.ruff_cache/`, `.pytest_cache/`, `*.pyc`. Add any missing entries — don't duplicate ones already present.

## Do NOT

- Do not create `app/` or any other source folders — that's `/backend-structure`.
- Do not run `git add`/`git commit`/push — leave that for the user.
- Do not self-edit `.claude/settings.json`.

## Verification

Run `uv sync` and report success. Run `uv run python -c "import fastapi, sqlalchemy, structlog, pydantic_settings, alembic, psycopg; print('ok')"` to confirm every dependency actually imports. Report exact versions installed (`uv pip list` or equivalent) so the user has a record.

## Next step

Tell the user to run `/backend-structure` next.
