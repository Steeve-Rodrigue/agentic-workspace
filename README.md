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

Each experiment lives in its own self-contained folder with its own
`pyproject.toml`, `uv.lock`, `.venv`, `.pre-commit-config.yaml`, `CLAUDE.md` and
`.claude/`:

- `financeIQ/` — invoice / bill analysis agent
- `shopmate/` — shopping assistant agent
- `langraph/` — LangGraph playground
- `another_project/` — job research agent

## Stack

- Python 3.13+
- Pydantic
- [uv](https://docs.astral.sh/uv/) for dependency management
- [ruff](https://docs.astral.sh/ruff/) for linting and formatting
- [pre-commit](https://pre-commit.com/) for git-hook enforcement

## Getting started

```bash
pre-commit install             # wire up git hooks (once per clone, at the root)
cd financeIQ                   # or any other project folder
uv sync                        # create that project's .venv
uv run ruff check .            # lint
uv run ruff format .           # format
uv run pytest                  # run tests
```

The root `.pre-commit-config.yaml` routes staged files to each project's
own `.pre-commit-config.yaml`; register new projects there.

## Status

Actively evolving. Structure and contents will change as new experiments
are added.
