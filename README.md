# Disruption Response Demo

Multi-agent logistics disruption demo (synthetic data, Streamlit HITL, Gemini + Langfuse + ChromaDB).

## Phase status

- **Phase 0:** Scaffold complete
- **Phase 1:** Synthetic fixtures + mock clients complete
- **Phase 2:** Multi-agent backend complete (Gemini + Chroma + local Langfuse)
- **Phase 3:** Coordinator Streamlit UI complete (HITL approve/reject + before/after)
- **Phase 4:** Evaluation metrics complete (Impact F1, CSRQ, Faithfulness×Clarity, SWE, EEDQ, TTAR)
- **Phase 5:** Demo hardening complete (one-command path, talk track, Langfuse walkthrough)

## Live demo (preferred)

```bash
# One-time setup (if needed)
make setup
# Edit .env — set GEMINI_API_KEY; Langfuse localhost keys — see docker/langfuse/README.md
make index

# Prep + next steps
./scripts/run_demo.sh
# or: make demo

# Start coordinator UI
./scripts/run_demo.sh --ui
# or: make ui
# → http://localhost:8501

# Optional: local traces
./scripts/run_demo.sh --langfuse
# → http://localhost:3000  (docs/demo_langfuse.md)

# Optional: quality scores
./scripts/run_demo.sh --scores
# or: make scores
```

**Talk track:** [docs/demo_talk_track.md](docs/demo_talk_track.md)  
**Langfuse walkthrough:** [docs/demo_langfuse.md](docs/demo_langfuse.md)

## Setup (detail)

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
make langfuse
# or: cd docker/langfuse && cp .env.example .env && docker compose up -d
# UI http://localhost:3000 — demo@localhost.local / demopassword123
# Live-demo clicks: docs/demo_langfuse.md
```

## Generate / refresh fixtures

```bash
python scripts/generate_synthetic_data.py
python scripts/smoke_phase1.py
python scripts/smoke_phase2.py
python scripts/smoke_phase3.py
python scripts/eval_phase4.py  # per-agent metrics + EEDQ + TTAR
```

## Run (individual entrypoints)

```bash
python demo.py                 # recommend path for canned case (CLI)
streamlit run ui/app.py        # coordinator UI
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
| `scripts/` | Data generation, smoke, Chroma index, `run_demo.sh` |
| `docs/` | Talk track + Langfuse walkthrough (Phase 5) |
| `docker/langfuse/` | Local Langfuse (observability UI at http://localhost:3000) |
| `Makefile` | `demo` / `ui` / `scores` / `langfuse` shortcuts |
| `config.py` | Env-backed settings |
| `demo.py` | Demo CLI entrypoint |

## Troubleshooting

| Symptom | Fix |
|---|---|
| `[fail] .venv not found` | `make setup` from repo root |
| `[fail] GEMINI_API_KEY is not set` | `cp .env.example .env` and add your key |
| `[warn] .chroma missing` | `make index` (needs Gemini key) |
| Langfuse traces empty | Use http://localhost:3000; keys in `.env` must match `docker/langfuse/.env` (run_demo warns on mismatch) |
| Repeat demo between audiences | `./scripts/run_demo.sh --check` (skip reset) or `make reset` to restore fixtures |

## HITL policy

No mock SAP TM or project44 write without a validated `ApprovalDecision` / `approval_id` from the coordinator UI.
