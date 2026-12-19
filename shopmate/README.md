# ShopMate

Agentic shopping assistant experiment.

- `notebook/` — exploration notebooks (use this folder's `.venv` as kernel)

```bash
uv sync               # create .venv
uv run ruff check .   # lint
uv run pytest         # tests
pre-commit run --config shopmate/.pre-commit-config.yaml --all-files   # from repo root
```
