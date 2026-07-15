# Disruption Response Demo — convenience targets (Phase 5)

PYTHON ?= .venv/bin/python
STREAMLIT ?= .venv/bin/streamlit
ROOT := $(abspath .)

.PHONY: help setup index demo prep ui scores langfuse langfuse-down reset talk track

help:
	@echo "Disruption Response Demo"
	@echo "  make setup      One-time: venv + pip install + copy .env.example"
	@echo "  make index      Build Chroma index for Impact retrieval"
	@echo "  make demo       Prep env + reset fixtures + print next steps"
	@echo "  make ui         Prep then start Streamlit (http://localhost:8501)"
	@echo "  make scores     Print per-agent metrics + EEDQ + TTAR"
	@echo "  make langfuse   Start local Langfuse (http://localhost:3000)"
	@echo "  make reset      Restore sample shipment fixtures"
	@echo "  make talk       Show path to talk track"
	@echo ""
	@echo "Or: ./scripts/run_demo.sh [--ui|--scores|--langfuse|--all|--check]"

setup:
	@test -d .venv || python3 -m venv .venv
	@$(PYTHON) -m pip install -q -r requirements.txt
	@test -f .env || cp .env.example .env
	@echo "[ok] venv + dependencies ready"
	@echo "Next: edit .env (set GEMINI_API_KEY), then: make index && make demo"

index:
	@$(PYTHON) scripts/index_chroma.py --index

demo prep:
	@./scripts/run_demo.sh

ui:
	@./scripts/run_demo.sh --ui

scores:
	@./scripts/run_demo.sh --scores

langfuse:
	@./scripts/run_demo.sh --langfuse

langfuse-down:
	cd docker/langfuse && docker compose down

reset:
	@$(PYTHON) -c "from mocks.demo_reset import ensure_baseline, reset_demo_fixtures; ensure_baseline(); print(reset_demo_fixtures())"

talk track:
	@echo "Talk track: $(ROOT)/docs/demo_talk_track.md"
	@echo "Langfuse:   $(ROOT)/docs/demo_langfuse.md"
