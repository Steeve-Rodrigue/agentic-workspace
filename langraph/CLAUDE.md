# CLAUDE.md — LangGraph playground

A place to learn LangGraph through small experiments. Not an app.

- The folder is `langraph`; the library is `langgraph` (two g's).
- Python 3.13 and **uv** only (`uv add`, `uv run`). No pip.
- LLM: Mistral via `langchain-mistralai`. Secrets live in `.env`; never read, print or commit it.
- One notebook per topic in `notebook/`. Each must run top to bottom on its own.
- Prefer small graphs that show one concept. Where possible, make them run without an LLM call.
