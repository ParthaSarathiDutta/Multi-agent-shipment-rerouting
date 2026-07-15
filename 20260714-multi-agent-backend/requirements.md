# Requirements: Multi-agent backend (Phase 2)

## Context

Next roadmap phase after Phase 1 ([specs/roadmap.md](../specs/roadmap.md)):

> Phase 2 — Multi-agent backend

Delivers the mission loop in [specs/Mission.md](../specs/Mission.md): multi-source disruption → affected shipments → constraint-aware ranked options → plain-language recommendation → **human approval** → mock SAP / project44 write. Stack per [specs/Techstack.md](../specs/Techstack.md).

## Scope (in)

1. Orchestrator sequencing Impact → Options → Recommendation → HITL → Execution
2. Impact, Options, Recommendation, Execution agents (replace Phase 0 stubs)
3. Pydantic validation on agent I/O
4. Langfuse instrumentation with safe degrade
5. Smoke path for canned case `CASE-GULF-HOU-001` using Phase 1 mocks/fixtures

## Scope (out)

- Coordinator Streamlit UI (Phase 3) — backend must be UI-ready via clean functions
- Formal metric runners / EEDQ (Phase 4)
- Regenerating synthetic datasets (Phase 1 owns fixtures)
- Autonomous writes without `ApprovalDecision`

## Decisions

| Topic | Decision |
|---|---|
| Feature unit | Entire Phase 2 |
| Folder / branch | `20260714-multi-agent-backend` / `feature/20260714-multi-agent-backend` |
| Data plane | Existing Phase 1 mocks + `data/*` only |
| Impact retrieval | **ChromaDB + Gemini Embedding 2** (required); filters as backup only |
| Recommendation LLM | **Gemini 3.5 Flash-Lite** (required — no template-only demo path) |
| Options depth | Top 3 constraint-safe options per affected shipment |
| HITL | No Execution without validated approve + `selected_option_id` |
| Observability | **Langfuse required** — span every agent; fail setup check if keys missing |
| UI | Not built here; keep agent API Streamlit-friendly |

## Locked tech (must honor)

- Synthetic / mock posture (no live Tomorrow.io / Portcast / project44 / SAP)
- Pydantic guardrails
- Gemini 3.5 Flash-Lite (LLM), Gemini Embedding 2 (Chroma), Langfuse tracing
- Human approval before writes
- Streamlit remains the future HITL UI (Phase 3)

## Setup required before implement (credentials + packages)

See checklist in the reply / keep `.env` gitignored. Must have:

1. `.env` with `GEMINI_API_KEY`, `LANGFUSE_PUBLIC_KEY`, `LANGFUSE_SECRET_KEY`, `LANGFUSE_HOST`
2. `pip install -r requirements.txt` (`google-genai`, `chromadb`, `langfuse`)
3. Confirm model IDs against your Google AI / Gemini access (`GEMINI_*_MODEL` overrides if names differ)
4. Run `python scripts/index_chroma.py --index` successfully once before Impact Agent relies on retrieval

## Open questions (resolved)

1. **Gemini / Langfuse / Chroma:** all in scope — user has access; do not waive for Phase 2.
2. Exact public model ID strings may need a one-time smoke call if defaults 404.

## Acceptance intent

A developer can run one smoke command on the canned Gulf/Houston case, review a structured recommendation package, approve an option, and see mock SAP + notification updates with an audit receipt — with zero unapproved writes, live Gemini text, Chroma-backed impact retrieval, and Langfuse traces for each agent.
