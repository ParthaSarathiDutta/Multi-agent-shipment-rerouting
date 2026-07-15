# Requirements: Synthetic data and mocks (Phase 1)

## Context

Next roadmap phase after completed Phase 0 ([specs/roadmap.md](../specs/roadmap.md)):

> Phase 1 — Synthetic data and mocks

Supports the mission in [specs/Mission.md](../specs/Mission.md): multi-source disruption → affected shipments → constraint-aware options, using the stack in [specs/Techstack.md](../specs/Techstack.md) with **no live vendor APIs**.

## Scope (in)

1. **Synthetic datasets** for Tomorrow.io-style weather, Portcast-style congestion, project44 exceptions/slots/rates, ~40 SAP TM shipments, and approved-carrier constraints.
2. **One canned disruption scenario** with labeled ground truth (affected shipments + preferred option ranks).
3. **Mock API clients** that read (and where needed write) local JSON under `data/`.
4. **Optional:** ChromaDB + Gemini Embedding 2 indexing of fixture text for later retrieval.

## Scope (out)

- Agent pipeline implementation (Phase 2)
- Streamlit coordinator screens (Phase 3) — may add a tiny data-browser later, not required here
- Evaluation metric runners beyond what ground truth enables later (Phase 4)
- Real external API credentials or AWS services

## Decisions

| Topic | Decision |
|---|---|
| Feature unit | Entire Phase 1 (same pattern as Phase 0 folder) |
| Folder / branch | `20260714-synthetic-data-and-mocks` / `feature/20260714-synthetic-data-and-mocks` |
| Generator model | Gemini 3.1 Flash-Lite (`GEMINI_DATA_MODEL`) |
| Schema guardrails | All fixtures validated with existing `schemas/` models (extend models only if fixture fields require it) |
| Demo narrative | Gulf weather risk + Port of Houston congestion; 3–5 affected loads including ≥1 hazmat |
| Mock write policy | Mocks may expose write helpers, but production-path SAP/project44 writes remain HITL-gated in Phase 2 Execution Agent |
| ChromaDB | Optional stretch — include if API key + time allow; otherwise waiver |

## Locked tech (must honor)

- Synthetic / mock posture only
- Pydantic validation on generated and loaded data
- Config via `config.py` / `.env` (`DATA_DIR`, `GEMINI_*`, `CHROMA_PATH`)
- Streamlit remains the future UI; this phase does not replace it with CLI-as-product

## Open questions (please confirm)

1. **ChromaDB in this phase?** Include optional embedding now, or defer entirely to Phase 2?
2. **Gemini API key ready?** If yes, generation script calls Gemini 3.1 Flash-Lite; if no, ship curated hand-authored JSON that still matches schemas and ground truth.

## Acceptance intent

Phase 2 can call mocks like real APIs, load a canned case, and compare Impact/Options outputs against `ground_truth.json` without any external freight vendor access.
