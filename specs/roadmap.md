# Roadmap

Features to implement for this project, ordered for a timed demo build. UI work is scheduled in parallel with backend quality — the coordinator UI is a first-class deliverable, not an afterthought.

## Phase 0 — Specs and scaffolding

- [x] Confirm mission, tech stack, and roadmap (`specs/`)
- [x] Scaffold repo: `data/`, `mocks/`, `agents/`, `ui/`, `evals/`, `demo` entrypoints
- [x] Wire env config for Gemini, Langfuse, ChromaDB paths
- [x] Add shared **Pydantic** schemas for events, shipments, options, recommendations, approvals

## Phase 1 — Synthetic data and mocks

- [x] Use **Gemini 3.1 Flash-Lite** to generate synthetic datasets for:
  - Tomorrow.io-style weather signals
  - Portcast-style port congestion
  - project44 exceptions, slots, rates
  - SAP TM active shipments (~40 loads)
  - Approved-carrier constraint lists (standard / hazmat / temp / oversized)
  - _(Delivered as curated validated fixtures + `scripts/generate_synthetic_data.py`; Gemini enrich optional when `GEMINI_API_KEY` is set.)_
- [x] Seed one canned disruption scenario with labeled ground truth (which shipments *should* be affected; preferred option ranks)
- [x] Implement mock API clients over JSON fixtures
- [x] Optionally embed fixture docs into **ChromaDB** with **Gemini Embedding 2** for retrieval during impact/recommendation steps
  - _(Waived without API key — `scripts/index_chroma.py --index` ready when key is available.)_

## Phase 2 — Multi-agent backend

- [x] **Orchestrator** — run the case pipeline; enforce no-write-before-approval
- [x] **Impact Agent** — map disruption signal → affected shipments (mock SAP + Chroma retrieval)
- [x] **Options Agent** — constraints + routing slots + cost ranking (top 3 options per shipment)
- [x] **Recommendation Agent** — plain-language package via Gemini (runtime model `gemini-flash-latest`) + Pydantic
- [x] **Execution Agent** — after approval only: mock SAP update + project44 notification + audit log
- [x] Instrument every agent span in **Langfuse**
  - _(Local Langfuse via `docker/langfuse`; UI at http://localhost:3000.)_

## Phase 3 — Coordinator UI (parity with backend)

- [x] Disruption case view (what happened, severity, sources)
- [x] Affected shipments table (commodity flags, current route, delay risk)
- [x] Ranked options with cost / ETA / constraint notes
- [x] Plain-language recommendation package
- [x] **Approve / Reject** actions (HITL gate)
- [x] Before/after SAP state and execution receipt
- [x] Light Langfuse link or run-id display for the live demo

## Phase 4 — Evaluation metrics (per agent + system)

Every agent ships with a metric. Ground truth comes from labeled synthetic data; LLM-as-judge uses **Gemini 3.1 Pro** (runtime: `GEMINI_JUDGE_MODEL`, default `gemini-pro-latest`). Run: `python scripts/eval_phase4.py`.

### Impact Agent — **Shipment Impact F1**

- [x] Precision / recall / F1 of predicted affected shipment IDs vs labeled set
- [x] Secondary: **Critical-miss rate** (fraction of hazmat / temp / oversized loads missed) — target 0 on the demo scenario

### Options Agent — **Constraint-Safe Rank Quality (CSRQ)**

Composite of:

1. [x] **Constraint Compliance Rate** — share of emitted options that violate approved-carrier rules (target **100% compliant / 0% violations**)
2. [x] **Slot Feasibility Rate** — share of options that exist in mock project44 capacity
3. [x] **Cost Ranking NDCG@3** — ranking quality vs oracle cost/delay labels

CSRQ fails the run if any constraint violation appears, even if NDCG is high. _(Implemented in `evals/options_csrq.py`.)_

### Recommendation Agent — better than NDCG alone

NDCG is useful for *ordering*, but this agent’s job is *communication*. Use:

1. [x] **Faithfulness Score (0–1)** — Gemini judge: every claim is grounded in Impact/Options outputs (no invented carriers, costs, or ETAs)
2. [x] **Coordinator Clarity Score (0–1)** — judge: readable by a non-technical ops coordinator without analyst help
3. [x] Ranking quality covered via Options NDCG@3 against labeled preferred ranks

Primary demo metric for this agent: **Faithfulness × Clarity** (penalizes fluent but wrong text).

### Execution Agent — **Safe Write Exactness (SWE)**

- [x] **Unauthorized Write Rate** — writes without valid approval (target **0**)
- [x] **Field Exactness** — approved option fields correctly applied to mock SAP
- [x] **Notification Success** — matching project44 notify record created
- [x] SWE = exactness only on approved paths; any unauthorized write zeros the metric

### Orchestrator — **Pipeline Integrity Score**

- [x] Correct step order (Impact → Options → Recommendation → HITL → Execution)
- [x] Case completion rate without unhandled exceptions
- [x] Latency to recommendation (soft SLA for demo storytelling; TTAR reported)

### Entire system — **End-to-End Decision Quality (EEDQ)**

**Idea:** one business-facing score that answers: *Did we put a safe, correct, approvable action in front of the coordinator and execute it faithfully after approval?*

\[
EEDQ = 0.25\cdot F1_{impact}
+ 0.25\cdot CSRQ
+ 0.20\cdot (Faithfulness \times Clarity)
+ 0.15\cdot PipelineIntegrity
+ 0.15\cdot SWE_{if\ approved,\ else\ PolicyHoldCredit}
\]

Where **PolicyHoldCredit = 1.0** if the coordinator rejects and the system writes nothing (correct safe behavior).

**Companion operational metric (report beside EEDQ):**

- [x] **Time-to-Actionable-Recommendation (TTAR)** — seconds from disruption trigger to UI-ready package

EEDQ emphasizes *decision quality and safety*; TTAR emphasizes *demo responsiveness*. _(Weights in `evals/eedq.py`; harness in `evals/runner.py`.)_

## Phase 5 — Demo hardening

- [x] One-command / one-click demo path (backend + UI)
  - _(`./scripts/run_demo.sh` / `make demo|ui|scores|langfuse`)_
- [x] Langfuse dashboard walkthrough ready
  - _(`docs/demo_langfuse.md`)_
- [x] Eval script that prints per-agent metrics + EEDQ for the canned scenario
  - _(`scripts/eval_phase4.py` via `./scripts/run_demo.sh --scores` / `make scores`)_
- [x] Talk track: mission → agents → UI approve → safe execute → scores
  - _(`docs/demo_talk_track.md`)_

## Feature checklist (summary)

| Feature | Priority |
|---|---|
| Synthetic multi-source data (Gemini 3.1 Flash-Lite) | P0 |
| Mock SAP / project44 / constraints | P0 |
| Impact / Options / Recommendation / Execution / Orchestrator | P0 |
| Pydantic guardrails on all agent I/O | P0 |
| HITL approve/reject before writes | P0 |
| Coordinator UI at backend parity | P0 |
| Langfuse tracing | P0 |
| ChromaDB + Gemini Embedding 2 retrieval | P1 |
| Per-agent evaluation metrics | P0 |
| System EEDQ + TTAR | P0 |
| Gemini 3.1 Pro judge reviews | P0 |

## Explicitly deferred

- Live vendor APIs and AWS production wiring
- Multi-user auth / enterprise work queue
- Full 45k-shipment scale test
- Fully autonomous SAP writes
