# Plan: Evaluation metrics (Phase 4)

Feature folder: `20260714-evaluation-metrics`  
Roadmap phase: **Phase 4 — Evaluation metrics (per agent + system)**  
Branch: `feature/20260714-evaluation-metrics`

## Goal

Implement measurable quality scores for every agent and the full pipeline on the canned Gulf/Houston case: Impact F1 (+ critical-miss), Options CSRQ, Recommendation Faithfulness × Clarity (Gemini 3.1 Pro judge), Execution SWE, Orchestrator Pipeline Integrity, system **EEDQ**, and companion **TTAR** — printable from one eval script using labeled synthetic ground truth.

## Phase 4 checklist (from roadmap)

1. Impact — Shipment Impact F1 (+ critical-miss rate; target 0 on demo)
2. Options — Constraint-Safe Rank Quality (CSRQ): compliance, slot feasibility, NDCG@3
3. Recommendation — Faithfulness, Clarity (judge), Faithfulness × Clarity; optional NDCG@3
4. Execution — Safe Write Exactness (SWE): unauthorized write rate, field exactness, notification success
5. Orchestrator — Pipeline Integrity (order, completion, latency soft SLA)
6. System — EEDQ formula + PolicyHoldCredit on reject; TTAR beside EEDQ

## Prerequisites

1. Phase 2–3 on `main` (agents, orchestrator, UI optional for TTAR wall-clock)
2. `data/ground_truth.json` preferred option ranks + affected IDs
3. `.env` with `GEMINI_API_KEY`; `GEMINI_JUDGE_MODEL` (default Gemini 3.1 Pro)
4. Empty/stub `evals/` package ready to replace

## Steps

### 1. Shared eval harness

- `evals/runner.py` (or equivalent): run canned case once (or reuse captured `CaseState`), collect timings.
- Paths: recommend-only, approve, reject — needed for SWE / PolicyHoldCredit.
- Always restore fixtures after approve paths (`mocks/demo_reset`).

### 2. Impact metrics

- Precision / recall / F1 vs `ground_truth.affected_shipment_ids`.
- Critical-miss: fraction of hazmat / temp / oversized ground-truth loads missing from prediction (demo target **0**).

### 3. Options CSRQ

- Constraint compliance rate (violations → CSRQ fail / zero component).
- Slot feasibility vs mock project44.
- NDCG@3 vs `preferred_option_ranks` (or oracle labels in ground truth).
- Composite CSRQ per roadmap; **hard fail** if any constraint violation.

### 4. Recommendation judge metrics

- Call **Gemini 3.1 Pro** (or configured judge model) with structured rubric:
  - Faithfulness 0–1 (grounded in Impact/Options only)
  - Clarity 0–1 (non-technical coordinator readable)
- Primary: Faithfulness × Clarity.
- Optional NDCG@3 if package asserts ordered top list.

### 5. Execution SWE

- Unauthorized write attempts / rate (target **0**).
- On approve: field exactness (carrier/route/status) + project44 notification present.
- On reject: PolicyHoldCredit = 1.0 when no writes.

### 6. Pipeline integrity + TTAR

- Assert Impact → Options → Recommendation → HITL → Execution order.
- Case completion without unhandled exceptions.
- Soft latency to recommendation (document threshold for demo storytelling).
- **TTAR**: seconds from case start to recommendation package ready.

### 7. EEDQ + report

- Implement weights from roadmap in `evals/eedq.py` (replace stub).
- `scripts/eval_phase4.py` (or `scripts/smoke_phase4.py`) prints per-agent scores + EEDQ + TTAR for `CASE-GULF-HOU-001`.
- Optionally attach scores to Langfuse if live; do not block Phase 4 if tracing is down.

### 8. Close

- Mark Phase 4 items done in `specs/roadmap.md` when [validation.md](validation.md) passes.
- Leave Phase 5 (one-click demo, talk track) unchecked.

## Out of scope

- Phase 5 one-command packaging and talk-track docs
- Multi-scenario eval suite beyond the canned case (stretch only)
- Live vendor APIs; changing agent ranking logic except to expose labels needed for metrics
- Full Streamlit “scores dashboard” (CLI print is enough; light UI display is optional stretch)

## Done when

One command prints Impact F1, CSRQ, Faithfulness×Clarity, SWE / PolicyHoldCredit, Pipeline Integrity, EEDQ, and TTAR for the canned case, and [validation.md](validation.md) required items pass.
