# Plan: Specs and scaffolding (Phase 0)

Feature folder: `20260714-specs-and-scaffolding`  
Roadmap phase: **Phase 0 — Specs and scaffolding**  
Branch: `feature/20260714-specs-and-scaffolding`

## Goal

Complete **all** of Phase 0: confirm the three specs documents, scaffold the repo layout, wire environment config for Gemini / Langfuse / ChromaDB, and add shared Pydantic schemas used by later phases.

## Phase 0 checklist (from roadmap)

1. Confirm mission, tech stack, and roadmap (`specs/`)
2. Scaffold repo: `data/`, `mocks/`, `agents/`, `ui/`, `evals/`, `demo` entrypoints
3. Wire env config for Gemini, Langfuse, ChromaDB paths
4. Add shared **Pydantic** schemas for events, shipments, options, recommendations, approvals

## Steps

### 1. Confirm specs

- Re-read Problem Statement, `specs/Mission.md`, `specs/Techstack.md`, `specs/roadmap.md`, and `suggested_architecture.md`.
- Fix contradictions (especially UI-first vs any leftover CLI-only language).
- Decide or defer UI framework (default: **Streamlit** per Techstack).
- Mark confirmation complete only after [validation.md](validation.md) “Specs” section passes.

### 2. Scaffold repo layout

Create empty-but-ready structure with `__init__.py` / placeholders as needed:

```text
data/           # synthetic fixtures land in Phase 1
mocks/          # mock API clients
agents/         # orchestrator + specialist agents
ui/             # coordinator UI
evals/          # per-agent + EEDQ metrics
src/ or schemas/# shared Pydantic models (see step 4)
demo.py         # or demo/ entrypoint for one-command run later
.env.example    # documented keys/paths (no secrets)
README.md       # how to install / run (minimal)
```

Use `.gitkeep` in empty data dirs if no files yet.

### 3. Wire env config

- Add `.env.example` with:
  - `GEMINI_API_KEY`
  - model name overrides if useful (`GEMINI_LLM_MODEL`, `GEMINI_JUDGE_MODEL`, `GEMINI_DATA_MODEL`, `GEMINI_EMBEDDING_MODEL`)
  - `LANGFUSE_PUBLIC_KEY`, `LANGFUSE_SECRET_KEY`, `LANGFUSE_HOST`
  - `CHROMA_PATH` (local persist directory)
- Add a small `config` module (e.g. `config.py` or `src/config.py`) that loads via `python-dotenv` and exposes typed settings (Pydantic `BaseSettings` preferred).
- Do **not** commit real `.env` secrets.

### 4. Shared Pydantic schemas

Implement schemas for at least:

- Disruption / signal events
- Shipments (SAP TM mock shape)
- Reroute options
- Recommendation package
- Approval / rejection payload
- (Optional) Execution receipt / audit record

Place them in a clear module (e.g. `schemas/` or `src/schemas/`) importable by agents, UI, mocks, and evals later.

### 5. Close Phase 0

- Walk full [validation.md](validation.md).
- Check off all four Phase 0 items in `specs/roadmap.md`.
- Leave Phase 1+ work unstarted (no synthetic generation, no agent logic beyond stubs if needed for imports).

## Out of scope (later phases)

- Gemini-generated synthetic datasets
- Working mock clients over real fixtures
- Agent business logic, Langfuse spans, Chroma indexing
- Full coordinator UI screens
- Evaluation metric computation

## Done when

All Phase 0 roadmap boxes are checked and [validation.md](validation.md) passes.
