# ShopMate

Customer-support agent for a fictional online store, built with Mistral.
It answers order and refund questions from retrieved data: the LLM decides
which tool to call, Python enforces the business rules.

## Setup

```bash
uv sync                # create .venv from uv.lock
cp .env.example .env   # then add your MISTRAL_API_KEY
```

Open `notebook/shopmate.ipynb` and select this folder's `.venv` as the kernel.

## Checks

```bash
uv run ruff check .    # lint
uv run ruff format .   # format
uv run pytest          # tests
pre-commit run --config shopmate/.pre-commit-config.yaml --all-files   # from the repo root
```
