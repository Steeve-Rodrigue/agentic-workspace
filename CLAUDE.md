# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Repository purpose

This is a personal sandbox for practicing agentic AI — small, self-contained
experiments (tool-calling agents, multi-agent orchestration, RAG pipelines,
autonomous task runners) rather than a single production application. See
README.md for the full description.

## Layout

One git repo, one self-contained folder per experiment:

- `financeIQ/` — invoice / bill analysis (claude-agent-sdk, FastAPI, pdfplumber, OCR)
- `shopmate/` — shopping assistant (minimal so far)

Each project folder has its own `pyproject.toml`, `uv.lock`, `.venv`,
`.python-version`, `.pre-commit-config.yaml`, `README.md` and `.claude/`
(agents, commands, skills, hooks). The root holds only README, LICENSE,
.gitignore, this file and the pre-commit router.

## Stack

- Python 3.13+
- Pydantic
- uv for dependency management and running commands
- ruff for linting and formatting
- pre-commit for git-hook enforcement of the above

Use this stack for new experiments unless there's a specific reason to
reach for something else.

## Commands

Run from inside a project folder (e.g. `cd financeIQ`):

- `uv sync` — install/update that project's environment from its `uv.lock`
- `uv run ruff check .` / `uv run ruff format .` — lint / format
- `uv run pytest` — run tests
- `uv add <package>` / `uv add --dev <package>` — add a dependency to that project

Pre-commit: git only runs the root `.pre-commit-config.yaml`, which routes
staged files to `<project>/.pre-commit-config.yaml` (needs `pre-commit` on
PATH; installed globally). `pre-commit run --all-files` at the root checks
everything. When adding a new project folder, add a router hook for it in
the root config and an `exclude` entry for the root-only hooks.

## Working here

- Each experiment is expected to live in its own folder and be
  self-contained, including whatever setup, build, lint, and test commands
  it needs on top of the shared stack above. Don't assume commands or
  tooling from one experiment apply to another.
- Before adding commands or architecture notes to this file, check whether
  they apply repo-wide or only to a specific experiment folder — prefer a
  README inside that folder for experiment-specific instructions, and keep
  this file for guidance that actually spans the whole repo.
- .gitignore already covers common Python and Node/JS artifacts, secrets
  (.env variants, keys, credentials), local vector-store caches (Chroma,
  Qdrant, FAISS), OS junk, and editor directories — extend it rather than
  duplicating patterns when a new experiment needs something else ignored.
