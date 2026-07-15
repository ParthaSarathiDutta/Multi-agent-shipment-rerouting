# Disruption Response Demo

Multi-agent logistics disruption demo (synthetic data, Streamlit HITL, Gemini + Langfuse + ChromaDB).

## Phase status

- **Phase 0:** Scaffold complete
- **Phase 1:** Synthetic fixtures + mock clients complete
- **Phase 2:** Multi-agent backend complete (Gemini + Chroma + local Langfuse)
- **Phase 3:** Coordinator Streamlit UI complete (HITL approve/reject + before/after)
- **Phase 4:** Evaluation metrics complete (Impact F1, CSRQ, Faithfulness×Clarity, SWE, EEDQ, TTAR)

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Set GEMINI_API_KEY in .env
# Langfuse (local): see docker/langfuse/README.md, then set LANGFUSE_* to localhost keys
python scripts/index_chroma.py --index
```

## Local Langfuse

```bash
cd docker/langfuse && cp .env.example .env && docker compose up -d
# UI http://localhost:3000 — demo@localhost.local / demopassword123
```

## Generate / refresh fixtures

```bash
python scripts/generate_synthetic_data.py
python scripts/smoke_phase1.py
python scripts/smoke_phase2.py
python scripts/smoke_phase3.py
python scripts/eval_phase4.py  # per-agent metrics + EEDQ + TTAR
```

## Run

```bash
python demo.py                 # recommend path for canned case
streamlit run ui/app.py        # coordinator UI (Phase 3)
python scripts/eval_phase4.py  # quality scores for canned case
```

## Layout

| Path | Purpose |
|---|---|
| `specs/` | Mission, tech stack, roadmap |
| `data/` | Synthetic fixtures (Phase 1) |
| `mocks/` | Mock vendor/SAP clients (Phase 1) |
| `agents/` | Orchestrator + specialists (Phase 2) |
| `schemas/` | Shared Pydantic guardrails |
| `ui/` | Streamlit coordinator UI (Phase 3) |
| `evals/` | Metrics including EEDQ (Phase 4) |
| `scripts/` | Data generation, smoke, Chroma index |
| `docker/langfuse/` | Local Langfuse (observability UI at http://localhost:3000) |
| `config.py` | Env-backed settings |
| `demo.py` | Demo entrypoint |

## HITL policy

No mock SAP TM or project44 write without a validated `ApprovalDecision` / `approval_id` from the coordinator UI.
