# CLAUDE.md — financeIQ

This file provides guidance to Claude Code when working in `financeIQ/`.
It is the only CLAUDE.md for this project — the repo root has none, and
guidance for the other project folders does not apply here.

## What it is

BillSense / FinanceIQ: an agent that reads invoice and receipt PDFs,
extracts their fields as JSON with a self-reported confidence score, and
categorises them. Currently in the exploration phase
(`notebooks/FinanceIQ.ipynb`, Phase 4: decision loop) before being moved
into a FastAPI backend.

## Layout

- `notebooks/` — exploration notebooks; paths resolve from the project
  folder (`os.path.abspath("..")` → `financeIQ/`)
- `data/` — sample invoices (`Invoice1-4.pdf`) and `billsense_schema_erd.html`
  (gitignored, never commit)
- `.env` — `ANTHROPIC_API_KEY` (gitignored, never read or print it)
- `app/` — planned FastAPI backend; `app/services/bill_parser_service.py`
  is referenced by the skills but does not exist yet
- `.claude/` — this project's agents, commands, skills and hooks

## Stack

claude-agent-sdk, FastAPI, Pydantic, pdfplumber, pdf2image + pytesseract
(OCR), argon2-cffi (password hashing). Run everything from this folder:
`uv sync`, `uv run ruff check .`, `uv run pytest`, `uv add <pkg>`.

## Agent design rules

- **Decision loop:** high confidence → accept; medium → retry once;
  still low → don't guess, return a pending elicitation (question for the
  user) instead of a finished invoice.
- **Retry means a different approach**, not the same call repeated —
  currently escalate from Haiku to Sonnet.
- Confidence bands are defined in the `confidence-rubric` skill; the
  threshold constants in `bill_parser_service.py` will be the single source
  of truth. Note: the notebook currently accepts at `>= 0.85` while the
  rubric says `>= 0.80` — align them when building the service.
- Categories are per-user rows, not a global enum; see the
  `bill-categories` skill (get-or-create, same pattern as vendors).
- Agents must answer in strict JSON (no markdown, no preamble) so output
  can be parsed directly.

## Repo context

`financeIQ/` is one self-contained project inside the `agentic-workspace` monorepo
(one git repo, one folder per experiment). Don't read, modify or assume
anything from sibling project folders; everything this project needs lives
in `financeIQ/`.

## Tooling

- Python 3.13+, Pydantic, uv, ruff, pre-commit — use this stack unless
  there's a specific reason not to.
- `uv sync` — install/update `.venv` from `uv.lock`
- `uv run ruff check .` / `uv run ruff format .` — lint / format
- `uv run pytest` — run tests
- `uv add <pkg>` / `uv add --dev <pkg>` — add a dependency (updates
  `pyproject.toml` and `uv.lock`)

## Pre-commit

Git only runs the repo root `.pre-commit-config.yaml`, which routes staged
files under `financeIQ/` to `financeIQ/.pre-commit-config.yaml` (ruff, whitespace/yaml/
toml checks, uv-lock; gitleaks runs at the root). Hook paths are relative to
the git root. Run this project's hooks by hand from the repo root with:
`pre-commit run --config financeIQ/.pre-commit-config.yaml --all-files`

## Ignored files

The root `.gitignore` covers Python artifacts, `.venv`, secrets (`.env`,
keys, credentials), `data/` folders, vector-store caches and editor junk —
extend it rather than duplicating patterns.
