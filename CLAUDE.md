# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Repository purpose

This is a personal sandbox for practicing agentic AI — small, self-contained
experiments (tool-calling agents, multi-agent orchestration, RAG pipelines,
autonomous task runners) rather than a single production application. See
README.md for the full description.

## Current state

No experiments exist yet — only the root tooling config (README.md,
LICENSE, .gitignore, this file, pyproject.toml, .pre-commit-config.yaml)
is in place.

## Stack

- Python 3.13+
- Pydantic
- uv for dependency management and running commands
- ruff for linting and formatting
- pre-commit for git-hook enforcement of the above

Use this stack for new experiments unless there's a specific reason to
reach for something else.

## Commands

- `uv sync` — install/update the environment from `uv.lock`
- `uv run ruff check .` — lint
- `uv run ruff format .` — format
- `uv run pytest` — run tests
- `uv run pre-commit run --all-files` — run all pre-commit hooks on demand
- `uv add <package>` / `uv add --dev <package>` — add a runtime/dev dependency (updates `pyproject.toml` and `uv.lock`)

`pre-commit install` has already been run against this clone's `.git/hooks`;
a fresh clone needs `uv run pre-commit install` once before hooks fire
automatically on commit.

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
