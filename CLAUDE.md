# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Repository purpose

This is a personal sandbox for practicing agentic AI — small, self-contained
experiments (tool-calling agents, multi-agent orchestration, RAG pipelines,
autonomous task runners) rather than a single production application. See
README.md for the full description.

## Current state

The repository has no code yet — only README.md, LICENSE, .gitignore, and
this file. There is no build system in place yet.

## Stack

- Python 3.13+
- Pydantic

Use this stack for new experiments unless there's a specific reason to
reach for something else.

## Working here

- Each experiment is expected to live in its own folder and be
  self-contained, including whatever setup, build, lint, and test commands
  it needs on top of the shared stack above. Don't assume commands or
  tooling from one experiment apply to another.
- Before adding commands or architecture notes to this file, check whether
  they apply repo-wide or only to a specific experiment folder — prefer a
  README inside that folder for experiment-specific instructions, and keep
  this file for guidance that actually spans the whole repo.
- .gitignore already covers common Python and Node/JS artifacts, secrets
  (.env variants, keys, credentials), local vector-store caches (Chroma,
  Qdrant, FAISS), OS junk, and editor directories — extend it rather than
  duplicating patterns when a new experiment needs something else ignored.
