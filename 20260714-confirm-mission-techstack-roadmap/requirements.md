# Requirements: Confirm mission, tech stack, and roadmap

## Context

Phase 0 first feature from [specs/roadmap.md](../specs/roadmap.md):

> Confirm mission, tech stack, and roadmap (`specs/`)

The logistics disruption case study needs a single agreed mission, an executable tech stack, and an ordered feature roadmap before scaffolding or agents begin. Specs were drafted earlier; this feature **confirms** they are complete, consistent, and sufficient to drive the rest of the build.

## Scope (in)

- Review and, if needed, lightly edit:
  - `specs/Mission.md` — overall mission, success criteria, non-goals
  - `specs/Techstack.md` — models, ChromaDB, Langfuse, Pydantic, UI priority, mocks
  - `specs/roadmap.md` — phased features and evaluation metrics (including EEDQ)
- Ensure alignment with:
  - Case study problem statement (`ProblemStatement.docx`)
  - `suggested_architecture.md` (demo-simplified multi-agent shape)
- Document confirmation outcome via this feature folder’s plan / validation
- Mark the corresponding roadmap checkbox when confirmed

## Scope (out)

- Implementing agents, UI, mocks, or eval scripts
- Creating synthetic datasets
- Changing production AWS / real-API architecture (demo remains synthetic)

## Decisions (locked for confirmation)

| Decision | Choice |
|---|---|
| Demo data | Synthetic fixtures; no live Tomorrow.io / Portcast / project44 / SAP APIs |
| Primary LLM | Gemini 3.5 Flash-Lite |
| Judge model | Gemini 3.1 Pro |
| Synthetic data model | Gemini 3.1 Flash-Lite |
| Embeddings | Gemini Embedding 2 + ChromaDB |
| Observability | Langfuse |
| Guardrails | Pydantic |
| UI | First-class (parity with backend); HITL approve/reject in UI |
| Agents (demo) | Orchestrator, Impact, Options, Recommendation, Execution |
| System metric | EEDQ (+ TTAR companion) |
| Writes | Human approval required before mock SAP / project44 writes |

## Open questions to resolve during confirmation (if any)

- Exact UI framework (Streamlit vs other) — Techstack allows “Streamlit or equivalent”; pick one during confirmation or explicitly defer to scaffold feature.
- Whether `suggested_architecture.md` stays as historical prompt log + architecture, or is trimmed to avoid contradicting UI-first specs.

## Acceptance intent

Stakeholders (or the builder acting as stakeholder for the timed demo) can point at `specs/` and answer “what are we building, with what stack, in what order?” without ambiguity.
