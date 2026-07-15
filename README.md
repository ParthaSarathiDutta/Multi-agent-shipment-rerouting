# Disruption Response Demo

Multi-agent logistics disruption demo (synthetic data, Streamlit HITL, Gemini + Langfuse + ChromaDB).

## Phase status

- **Phase 0:** Scaffold complete
- **Phase 1:** Synthetic fixtures + mock clients complete (curated Gulf/Houston scenario)

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env and set GEMINI_API_KEY (and Langfuse keys when ready)
```

## Generate / refresh fixtures

```bash
python scripts/generate_synthetic_data.py          # curated fixtures (default)
python scripts/generate_synthetic_data.py --gemini # enrich narrative if API key set
python scripts/smoke_phase1.py                     # validate mocks + ground truth
python scripts/index_chroma.py --index             # optional Chroma (needs API key)
```

## Run

```bash
python demo.py                 # config / status check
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
| `scripts/` | Data generation, smoke, Chroma index |
| `config.py` | Env-backed settings |
| `demo.py` | Demo entrypoint |

## HITL policy

No mock SAP TM or project44 write without a validated `ApprovalDecision` / `approval_id` from the coordinator UI.
