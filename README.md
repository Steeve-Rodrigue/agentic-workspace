# Agentic Workspace

A personal sandbox for learning and practicing agentic AI — small,
self-contained experiments rather than a single production app.

## Purpose

This repo exists to build intuition for how AI agents work in practice:
tool use, memory, planning, and orchestration, along with the failure
modes that only show up once you actually build the thing. Expect a mix
of throwaway scripts, half-finished ideas, and the occasional polished
experiment.

## What you might find here

- Single-agent setups with tool calling and memory
- Multi-agent orchestration and hand-offs
- RAG pipelines for knowledge-grounded agents
- Autonomous / long-running task experiments
- Notes on what worked, what didn't, and why

Each experiment generally lives in its own folder with whatever setup
instructions it needs, on top of the shared stack below.

## Stack

- Python 3.13+
- Pydantic
- [uv](https://docs.astral.sh/uv/) for dependency management
- [ruff](https://docs.astral.sh/ruff/) for linting and formatting
- [pre-commit](https://pre-commit.com/) for git-hook enforcement

## Getting started

\`\`\`bash
uv sync                        # install dependencies into .venv
uv run pre-commit install      # wire up git hooks (once per clone)
\`\`\`

Common commands:

\`\`\`bash
uv run ruff check .    # lint
uv run ruff format .   # format
uv run pytest          # run tests
\`\`\`

## Status

Actively evolving. Structure and contents will change as new experiments
are added.
