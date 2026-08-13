---
description: Generate the app/ layer structure, config, DB engine, and CLAUDE.md conventions (step 2 of 6)
argument-hint: "[project-name]"
---
<!-- .claude/commands/backend-structure.md -->
Generate the core application folder structure and code for a FastAPI + async SQLAlchemy backend. This is step 2 of the `backend-*` scaffolding family. This command is generic — no project-specific domain logic, naming, or references to any spec/roadmap file belong here.

## Prerequisite

Assumes `/backend-init` has already run: `pyproject.toml` exists with `fastapi`, `sqlalchemy[asyncio]`, `pydantic-settings`, `structlog`, `psycopg[binary,pool]`, `alembic` as dependencies. If any of these are missing, stop and tell the user to run `/backend-init` first.

## Steps

1. Create this folder structure, with an empty `__init__.py` in every Python package directory:
   ```
   app/
   ├── __init__.py
   ├── main.py
   ├── config.py
   ├── database.py
   ├── routers/__init__.py
   ├── models/__init__.py
   ├── schemas/__init__.py
   ├── services/__init__.py
   └── repos/__init__.py
   tests/__init__.py
   ```

2. Write `app/config.py` using pydantic-settings v2 — typed fields, reads from `.env`, never scattered `os.getenv` elsewhere in the codebase:
   ```python
   from pydantic_settings import BaseSettings, SettingsConfigDict


   class Settings(BaseSettings):
       model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

       app_name: str = "Backend"
       environment: str = "development"
       debug: bool = False
       database_url: str
       log_level: str = "INFO"


   settings = Settings()
   ```
   Set `app_name` to the project name (from `$ARGUMENTS` or the directory name) rather than the literal placeholder above.

3. Write `app/database.py` using SQLAlchemy 2.0 async patterns — no deprecated `declarative_base()`:
   ```python
   from collections.abc import AsyncGenerator

   from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
   from sqlalchemy.orm import DeclarativeBase

   from app.config import settings

   engine = create_async_engine(settings.database_url, pool_pre_ping=True, echo=settings.debug)
   async_session_factory = async_sessionmaker(engine, expire_on_commit=False)


   class Base(DeclarativeBase):
       pass


   async def get_db() -> AsyncGenerator[AsyncSession, None]:
       async with async_session_factory() as session:
           yield session
   ```

4. Write `app/main.py` using the FastAPI `lifespan` context manager (never the deprecated `@app.on_event`), with `structlog` configured — never bare `print` anywhere in the codebase:
   ```python
   from collections.abc import AsyncIterator
   from contextlib import asynccontextmanager

   import structlog
   from fastapi import FastAPI

   from app.config import settings
   from app.database import engine

   logger = structlog.get_logger()


   @asynccontextmanager
   async def lifespan(app: FastAPI) -> AsyncIterator[None]:
       logger.info("startup", environment=settings.environment)
       yield
       await engine.dispose()
       logger.info("shutdown")


   app = FastAPI(title=settings.app_name, lifespan=lifespan)
   ```
   Leave `app.include_router(...)` calls to be added by `/backend-health` and future routers — don't reference a router module that doesn't exist yet.

5. Generate a generic CLAUDE.md hierarchy documenting the conventions just established — write these as durable, project-agnostic engineering rules, not task notes:

   **`CLAUDE.md`** (repo root):
   - Tech stack: Python 3.12+, `uv`, FastAPI, SQLAlchemy 2.0 (async) + Alembic, Postgres, pydantic-settings, structlog, pytest, ruff, Docker Compose.
   - Layering: `routers` (HTTP only — validation and delegation, no business logic) → `services` (business logic; never touch the DB directly) → `repos` (the only layer that talks to the database) → `models` (SQLAlchemy ORM) / `schemas` (pydantic request/response).
   - Config only via `app/config.py` (pydantic-settings) — never `os.getenv` scattered in code.
   - Structured logging via `structlog` only — never bare `print`.
   - Type hints required on all function signatures.
   - Tests live in `/tests`, mirroring the `app/` structure.

   **`app/CLAUDE.md`**: restates the layering rule and how a request flows router → service → repo → DB, plus error-handling conventions (e.g. raise typed exceptions in services, translate to HTTP errors in routers).

   **`app/repos/CLAUDE.md`**: repos are the only layer that issues database queries; every repo function should have a corresponding test. Note explicitly: *if this project is multi-tenant, add a rule here that every repo function takes the tenant/user id as its first parameter — that decision is project-specific and not assumed by this generic scaffold.*

6. Write a `Makefile` at the repo root with convenience targets wrapping the `uv`/Docker/Alembic commands used across this whole `backend-*` family, so they don't have to be memorized or re-typed. Some targets (`docker-*`, `migrate`, `revision`) depend on files created by later steps (`/backend-docker`, `/backend-health`) — that's fine, define them anyway; they just aren't runnable until those steps have completed, same as `app/main.py` referencing a router that doesn't exist until `/backend-health`:
   ```makefile
   .PHONY: install run test lint format check migrate revision docker-up docker-down docker-logs precommit clean

   install: ## Sync dependencies (runtime + dev)
   	uv sync

   run: ## Run the dev server with auto-reload
   	uv run uvicorn app.main:app --reload

   test: ## Run the test suite with coverage
   	uv run pytest --cov=app

   lint: ## Check lint rules (no changes)
   	uv run ruff check .

   format: ## Auto-fix lint issues and format code
   	uv run ruff check --fix .
   	uv run ruff format .

   check: lint ## Lint + format-check, no writes (what CI runs)
   	uv run ruff format --check .

   migrate: ## Apply migrations up to head
   	uv run alembic upgrade head

   revision: ## Autogenerate a new migration (usage: make revision m="add users table")
   	uv run alembic revision --autogenerate -m "$(m)"

   docker-up: ## Start api + db + adminer
   	docker compose up -d

   docker-down: ## Stop and remove containers
   	docker compose down

   docker-logs: ## Tail logs from all services
   	docker compose logs -f

   precommit: ## Run all pre-commit hooks against the whole repo
   	uv run pre-commit run --all-files

   clean: ## Remove caches and bytecode
   	find . -type d -name '__pycache__' -exec rm -rf {} +
   	rm -rf .pytest_cache .ruff_cache
   ```

## Do NOT

- Do not write any domain models (users, orders, whatever the app is actually about) — this command only creates the skeleton.
- Do not create `app/routers/health.py` — that's `/backend-health`.
- Do not run `git add`/`git commit`.

## Verification

Run `uv run python -c "from app.main import app; print(app.title)"` to confirm the app imports cleanly with no routers wired in yet. Run `make -n test` (or similar dry-run target) to confirm the `Makefile` parses. Report the file tree created, including the `Makefile`.

## Next step

Tell the user to run `/backend-health` next.
