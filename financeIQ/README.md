# FinanceIQ

Agentic invoice / bill analysis experiment: extracts data from invoice PDFs
(pdfplumber, OCR via pytesseract) and categorises it with the Claude Agent SDK.

- `notebooks/` — exploration notebooks (use this folder's `.venv` as kernel)
- `data/` — sample invoices and schema ERD (gitignored)
- `.env` — API keys (gitignored)

```bash
uv sync               # create .venv
uv run ruff check .   # lint
uv run pytest         # tests
pre-commit run --config financeIQ/.pre-commit-config.yaml --all-files   # from repo root
```
