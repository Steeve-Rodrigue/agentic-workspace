---
description: Add Dockerfile, docker-compose (api + db + adminer), and env files (step 5 of 6)
argument-hint: "[project-name]"
---
<!-- .claude/commands/backend-docker.md -->
Add Docker packaging and a local Compose stack — the API, a Postgres database, and Adminer for inspecting/manipulating the database through a web UI. This is step 5 of the `backend-*` scaffolding family.

## Prerequisite

Assumes `/backend-structure` has already run: `app/main.py` exists (needed for the container's run command). If not, stop and tell the user to run `/backend-structure` first.

## Steps

1. Write `Dockerfile` — multi-stage, `uv`-based, non-root runtime user:
   ```dockerfile
   FROM ghcr.io/astral-sh/uv:python3.12-bookworm-slim AS builder
   ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy
   WORKDIR /app
   COPY pyproject.toml uv.lock ./
   RUN uv sync --frozen --no-install-project --no-dev
   COPY . .
   RUN uv sync --frozen --no-dev

   FROM python:3.12-slim-bookworm AS runtime
   RUN useradd --create-home --uid 1000 appuser
   WORKDIR /app
   COPY --from=builder --chown=appuser:appuser /app /app
   ENV PATH="/app/.venv/bin:$PATH"
   USER appuser
   EXPOSE 8000
   CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
   ```

2. Write `docker-compose.yml` with three services — `api`, `db`, and **`adminer`** (a lightweight web UI for browsing and manipulating the Postgres database directly, useful while iterating on schema/migrations):
   ```yaml
   services:
     api:
       build: .
       ports: ["8000:8000"]
       env_file: .env
       depends_on:
         db:
           condition: service_healthy

     db:
       image: postgres:17-alpine
       environment:
         POSTGRES_USER: ${POSTGRES_USER:-app}
         POSTGRES_PASSWORD: ${POSTGRES_PASSWORD:-app}
         POSTGRES_DB: ${POSTGRES_DB:-app}
       ports: ["5432:5432"]
       volumes: ["pgdata:/var/lib/postgresql/data"]
       healthcheck:
         test: ["CMD-SHELL", "pg_isready -U ${POSTGRES_USER:-app}"]
         interval: 5s
         timeout: 5s
         retries: 5

     adminer:
       image: adminer:latest
       ports: ["8080:8080"]
       depends_on: ["db"]

   volumes:
     pgdata:
   ```
   Substitute `app`/`POSTGRES_*` defaults with the actual project name (from `$ARGUMENTS` or the directory name) where it reads naturally, e.g. as the default DB/user name.

3. Write `.dockerignore`:
   ```
   .venv/
   __pycache__/
   *.pyc
   .git/
   .github/
   .env
   .env.*
   !.env.example
   .pytest_cache/
   .ruff_cache/
   .claude/
   *.md
   ```

4. Write `.env.example` with dev-safe placeholder values only — never real secrets:
   ```
   APP_NAME=<project-name>
   ENVIRONMENT=development
   DEBUG=true
   LOG_LEVEL=INFO

   POSTGRES_USER=app
   POSTGRES_PASSWORD=app
   POSTGRES_DB=app
   DATABASE_URL=postgresql+psycopg://app:app@db:5432/app
   ```
   Note: `DATABASE_URL` here points at the `db` service name for use inside Docker Compose. If the user runs the API locally (outside Compose) against the same Postgres container, they'll need `localhost` instead of `db` in their local `.env` — mention this explicitly rather than leaving it implicit.

5. Confirm `.gitignore` already excludes `.env` (not `.env.example`) — check rather than blindly re-adding.

## Do NOT

- Do not commit a real `.env` file, ever.
- Do not remove the `adminer` service — it's included intentionally for database inspection/manipulation during development.

## Verification

```bash
docker compose up --build -d
curl -sf http://localhost:8000/health   # expect {"status":"ok"}
```
Also confirm Adminer is reachable: `curl -sf -o /dev/null -w "%{http_code}" http://localhost:8080` should return `200`. Then `docker compose down`. Report actual output, not assumed success — if `/health` fails, check `docker compose logs api` and report what's wrong rather than guessing.

## Next step

Tell the user to run `/backend-ci` next.
