# Disruption Response Demo

Multi-agent logistics disruption demo (synthetic data, Streamlit HITL, Gemini + Langfuse + ChromaDB).

## Phase 0 status

Scaffold complete: specs confirmed, packages created, env config + shared Pydantic schemas ready.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env and set GEMINI_API_KEY (and Langfuse keys when ready)
```

## Run

```bash
python demo.py                 # scaffold status / config check
streamlit run ui/app.py        # coordinator UI placeholder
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
| `config.py` | Env-backed settings |
| `demo.py` | Demo entrypoint |

## HITL policy

No mock SAP TM or project44 write without a validated `ApprovalDecision` from the coordinator UI.
