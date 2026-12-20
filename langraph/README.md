# LangGraph playground

Small experiments to learn LangGraph: state, routing, tools, memory and human approval.

## Setup

```bash
uv sync                # create .venv from uv.lock
cp .env.example .env   # then add your MISTRAL_API_KEY
```

Open `notebook/langgraph_basics.ipynb` and select this folder's `.venv` as the kernel.

| Section | Concept | API key? |
|---|---|---|
| 1 | State, nodes, edges, conditional routing | No |
| 2 | Human approval with `interrupt()` and a checkpointer | No |
| 3 | Mistral tool-calling agent with memory | Yes |
| 5 | Agent using tools from MCP servers (LangChain docs, then your own) | Only for the agent |

## Checks

```bash
uv run ruff check .    # lint
uv run ruff format .   # format
pre-commit run --config langraph/.pre-commit-config.yaml --all-files   # from the repo root

#https://mermaid.ai/app/projects/e00b9d6f-950a-497d-a6f8-28388e664a3e/diagrams/8b853fa5-5b2c-4517-bb9e-287b564e59bb/edit
```
