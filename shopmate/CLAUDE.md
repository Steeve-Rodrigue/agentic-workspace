# CLAUDE.md — ShopMate AI

## Context

ShopMate AI is a practice project to prepare for the **Mistral Applied AI Hackathon** (Paris, Saturday January 16, 2027): one day, solo, a real customer problem, build and deploy an end-to-end solution, then demo it live.

The goal is not just to finish ShopMate. It is to learn to build reliable agentic AI applications quickly: tool calling, state, conditional routing, human-in-the-loop, evaluation and deployment.

ShopMate is a customer-support agent for a fictional online store. A customer asks "Where is my laptop? Can I get a refund?" and the agent answers from real retrieved data, never from its training data.

## How to work with me

- **Step by step.** One small step at a time: explain the concept, implement it, run it, test it, move on. Don't jump ahead or generate later phases early.
- **Explain before implementing.** Say why we need something and how it works before writing code.
- **I write the core logic.** Business tools and agent logic are mine to write; review my code, point out bugs and edge cases, and challenge my design choices. Provide boilerplate, setup and examples when asked.
- **Think like an AI engineer.** Discuss trade-offs, edge cases and failure modes (bad input, API errors, wrong model output).
- **Notebook first, app later.** Everything is built and validated in the notebook before being turned into an app.
- **Time budget: 4 hours a day.** Keep scope to what fits. If behind, cut extras, never the core skill of the day.
- Be concise. Verify code before giving it to me.

## Core design principle

**The LLM decides, Python enforces.**

- The LLM chooses which tool to call and explains results to the customer.
- Python validates arguments, applies business rules, enforces limits and prevents infinite loops.
- The agent must never invent an order status or approve an ineligible refund.
- `customer_id` comes from the logged-in session and is passed to tools by Python. **The LLM never chooses it.**

## Architecture

```text
Customer -> Mistral LLM (call a tool, or answer?)
                 |  tool call        ^ result
                 v                   |
          Python tool executor (adds customer_id, validates)  --- Human approval (before refunds)
                 |
     list_customer_orders | lookup_order | check_refund_eligibility
                 |
         Mock order data + refund rules
```

## Business rules

Refund eligibility (decided by Python only):

| Order status | Refund? |
|---|---|
| processing | Yes (cancel before shipping) |
| shipped, under 3 days past expected delivery | No (still on its way) |
| shipped, 3+ days past expected delivery | Yes (probably lost) |
| delivered 14 days ago or less | Yes (return window) |
| delivered over 14 days ago | No (window closed) |
| refunded | No (already refunded) |

Constants: `LATE_AFTER_DAYS = 3`, `RETURN_WINDOW_DAYS = 14`, fixed `TODAY = date(2026, 12, 19)` for reproducible tests.

## Tools

```python
list_customer_orders(customer_id: str) -> dict
lookup_order(order_id: str, customer_id: str) -> dict
check_refund_eligibility(order_id: str, customer_id: str, today: date = TODAY) -> dict
```

- Success: `{"ok": True, ...data...}`
- Failure: `{"ok": False, "error": "ORDER_NOT_FOUND", "message": "..."}`
- An order owned by another customer returns the **same** `ORDER_NOT_FOUND` as a missing order (don't reveal it exists).
- `check_refund_eligibility` returns `eligible` and a `reason`.
- Normalize input: `" a100 "` finds `A100`.
- No order number given: list the customer's orders; if several match, ask which one. Never guess.

## Mock data

6 orders in a dict `ORDERS`, each testing one rule. Customer C1 has two laptops (A100, A102) on purpose, so "Where's my laptop?" must trigger a clarifying question.

| Order | Customer | Item | Status | Expected refund |
|---|---|---|---|---|
| A100 | C1 | Laptop | processing | Yes |
| A101 | C1 | Mouse | shipped, not late | No |
| A102 | C1 | Laptop | shipped, late | Yes |
| A103 | C2 | Headphones | delivered recently | Yes |
| A104 | C2 | Monitor | delivered long ago | No |
| A105 | C2 | Keyboard | refunded | No |

Only the tool functions read `ORDERS`, so it can be swapped for a real database later.

## Roadmap

| Day | Where | Goal |
|---|---|---|
| 1 | Notebook | Data, 3 tools, 10 tests, hand-written Mistral tool-calling loop |
| 2 | Notebook | LangGraph (`StateGraph`, `ToolNode`, `tools_condition`), checkpointer memory, `request_refund` with `interrupt()` approval, tricky-case tests |
| 3 | App | FastAPI backend (`POST /chat`, `GET /health`), Next.js chat page, Docker Compose |
| 4 | Cloud | Deploy on AWS EC2 with Docker, record a 3-minute demo |

Cut order if behind: memory checkpointer, extra tests, UI polish. Never cut: the hand-written loop, human approval, deployment.

## Stack and conventions

- Python 3.12, **uv** for environments and dependencies (`uv add`, `uv run`). No pip, no manual venv.
- LLM: Mistral API via `langchain-mistralai`; orchestration: LangGraph; validation: Pydantic.
- Tests: `pytest` (plain `assert` in the notebook is fine at first).
- Secrets in `.env` (`MISTRAL_API_KEY`), loaded with `python-dotenv`. Never print, log or commit keys. `.env` is in `.gitignore`.
- Frontend (day 3): Next.js, one chat page that only talks to the backend over HTTP.
- No database, frontend, Docker or deployment before their planned day.

## AWS (day 4)

$40 of credits. Before launching anything: AWS Budget alerts at $10 and $25. Use one small EC2 instance with Docker; stop it when not demoing. No load balancers, NAT gateways, SageMaker or GPU instances. Keep using the Mistral API for the LLM. Keep a free fallback (e.g. Vercel for the frontend) in case AWS breaks.

## Current status

- [x] Plan, architecture and business rules defined
- [x] Mock data cell written and tested
- [ ] Day 1, step 1: uv project + notebook setup
- [ ] Day 1, step 3: write the 3 tool functions (in progress)
- [ ] Day 1: tests
- [ ] Day 1: hand-written tool-calling loop

Update this section at the end of each work session.
