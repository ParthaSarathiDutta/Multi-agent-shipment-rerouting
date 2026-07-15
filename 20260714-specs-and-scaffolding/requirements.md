# Requirements: Specs and scaffolding (Phase 0)

## Context

This feature implements **entire Phase 0** from [specs/roadmap.md](../specs/roadmap.md):

> Phase 0 — Specs and scaffolding

It is the foundation for the multi-agent disruption demo described in [specs/Mission.md](../specs/Mission.md), using the stack in [specs/Techstack.md](../specs/Techstack.md).

## Scope (in)

1. **Confirm specs** — Mission, Techstack, and Roadmap are complete, consistent, and locked enough to build against.
2. **Scaffold repo** — Create `data/`, `mocks/`, `agents/`, `ui/`, `evals/`, and demo entrypoints (plus supporting config/schema packages as needed).
3. **Env config** — Document and load Gemini, Langfuse, and ChromaDB settings without committing secrets.
4. **Pydantic schemas** — Shared models for events, shipments, options, recommendations, and approvals (guardrails baseline).

## Scope (out)

- Phase 1 synthetic data generation and populated JSON fixtures
- Phase 2 agent implementations (beyond empty modules / stubs)
- Phase 3 UI implementation (beyond `ui/` package placeholder)
- Phase 4 eval metric runners
- Live vendor APIs or AWS infrastructure

## Decisions

| Topic | Decision |
|---|---|
| Feature unit | Whole Phase 0 (not only “confirm specs”) |
| Folder / branch naming | `20260714-specs-and-scaffolding` / `feature/20260714-specs-and-scaffolding` |
| UI framework default | Streamlit (unless changed during specs confirmation) |
| Config loading | `python-dotenv` + Pydantic settings |
| Schema location | Dedicated `schemas/` package at repo root (or `src/schemas/` if a `src/` layout is chosen during scaffold — pick one and stick to it) |
| Empty dirs | Use `.gitkeep` so Git tracks structure |
| Secrets | `.env` gitignored; `.env.example` committed |

## Locked tech (from Techstack — must be reflected in env example)

- Gemini 3.5 Flash-Lite (LLM)
- Gemini 3.1 Pro (judge)
- Gemini 3.1 Flash-Lite (synthetic data)
- Gemini Embedding 2 + ChromaDB
- Langfuse
- Pydantic guardrails
- UI first-class with HITL before writes

## Acceptance intent

After this feature, a developer can clone the branch, copy `.env.example` → `.env`, install deps, import shared schemas, and see the empty package layout ready for Phase 1 — with Phase 0 roadmap items checked off.
