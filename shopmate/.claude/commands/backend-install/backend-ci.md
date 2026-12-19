---
description: Add a GitHub Actions CI workflow running ruff and pytest against real Postgres (step 6 of 6)
argument-hint: ""
---
<!-- .claude/commands/backend-ci.md -->
Add a GitHub Actions CI workflow that lints and tests the backend on every push, using a real Postgres service container. This is step 6 (final) of the `backend-*` scaffolding family.

## Prerequisite

Assumes `/backend-quality` (ruff config) and `/backend-health` (tests to run) have already run. If either hasn't, stop and tell the user which one to run first.

## Steps

Write `.github/workflows/ci.yaml`:
```yaml
name: CI
on:
  push:
    branches: [main]
  pull_request:
jobs:
  test:
    runs-on: ubuntu-latest
    services:
      postgres:
        image: postgres:17-alpine
        env:
          POSTGRES_USER: app
          POSTGRES_PASSWORD: app
          POSTGRES_DB: app
        ports: ["5432:5432"]
        options: >-
          --health-cmd "pg_isready -U app"
          --health-interval 5s --health-timeout 5s --health-retries 5
    env:
      DATABASE_URL: postgresql+psycopg://app:app@localhost:5432/app
    steps:
      - uses: actions/checkout@v4
      - uses: astral-sh/setup-uv@v3
        with:
          enable-cache: true
      - run: uv sync --all-extras --dev
      - run: uv run ruff check .
      - run: uv run ruff format --check .
      - run: uv run pytest --cov=app
```
Substitute `app`/`POSTGRES_*` for whatever project-specific DB name was used in `/backend-docker`'s `.env.example`, if it was changed from the default, so both stay consistent.

## Do NOT

- Do not use `sqlite` or a mocked database in CI — the whole point is testing against the same engine used in production.
- Do not push or trigger the workflow yourself — this command only writes the file.

## Verification

- Validate the YAML parses: `uv run python -c "import yaml; yaml.safe_load(open('.github/workflows/ci.yaml'))"` (add `pyyaml` as a transient check dependency only if not already available, or use `python -c "import yaml"` fallback logic — if `yaml` isn't importable, do a basic structural read-through instead and say so).
- Explicitly tell the user that a genuinely green run can't be confirmed from here — that requires pushing to GitHub and checking Actions.

## Done

This is the last step in the `backend-*` family. Summarize what was scaffolded across all six steps with a status table:

| Step | What it added |
|---|---|
| `/backend-init` | uv-managed pyproject.toml, deps |
| `/backend-structure` | app/ layout, config, DB engine, CLAUDE.md conventions |
| `/backend-health` | /health endpoint, Alembic, smoke test |
| `/backend-quality` | ruff, pre-commit |
| `/backend-docker` | Dockerfile, compose (api+db+adminer), env files |
| `/backend-ci` | GitHub Actions workflow |

Tell the user to review everything with `git status`/`git diff` and use their commit workflow (e.g. `/commit` if available) — this command family never commits on its own.
