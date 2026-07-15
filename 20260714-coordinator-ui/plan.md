# Plan: Coordinator UI (Phase 3)

Feature folder: `20260714-coordinator-ui`  
Roadmap phase: **Phase 3 — Coordinator UI (parity with backend)**  
Branch: `feature/20260714-coordinator-ui`

## Goal

Replace the Streamlit placeholder with a coordinator-facing review UI that has **parity with the Phase 2 backend**: show the disruption case, affected shipments, ranked options, plain-language recommendation, **Approve / Reject** (HITL), before/after mock SAP state + execution receipt, and a light link to the Langfuse run for the live demo.

## Phase 3 checklist (from roadmap)

1. Disruption case view (what happened, severity, sources)
2. Affected shipments table (commodity flags, current route, delay risk)
3. Ranked options with cost / ETA / constraint notes
4. Plain-language recommendation package
5. **Approve / Reject** actions (HITL gate)
6. Before/after SAP state and execution receipt
7. Light Langfuse link or run-id display for the live demo

## Prerequisites

1. Phase 2 agents on `main` (`run_until_recommendation`, `execute_approved`, `reject_case`)
2. `.env` with `GEMINI_API_KEY`; local Langfuse optional but preferred for the link (`LANGFUSE_HOST=http://localhost:3000`)
3. `streamlit` in `requirements.txt`; Chroma index available if Impact uses retrieval
4. Canned case `CASE-GULF-HOU-001` fixtures under `data/`

## Steps

### 1. Session + orchestration wiring

- Drive UI from `agents.orchestrator` only (no duplicate agent logic in Streamlit).
- Store `CaseState` (or serializable snapshots) in `st.session_state`.
- Primary path: load / run canned case `CASE-GULF-HOU-001`.
- “Run analysis” button → `run_until_recommendation`; show spinner / status while Gemini runs.

### 2. Disruption case view

- Headline from signals / canned scenario: weather + port congestion (and any project44 exception summary).
- Severity, sources (Tomorrow.io-style / Portcast-style / project44 — labeled as demo sources), case id.
- Clear “awaiting decision” vs “approved/rejected/executed” status.

### 3. Affected shipments table

- Columns: shipment id, commodity / flags (hazmat, temp, oversized), origin→destination, current carrier/route, delay risk / impact reason if available.
- Source rows from Impact output on `CaseState`.

### 4. Ranked options

- Per shipment or focused on package top recommendation: show top ≤3 options with cost, ETA/delay delta, constraint notes, rank score.
- Let coordinator select which option to approve (default = package `top_option_id`).

### 5. Recommendation package

- Render plain-language fields from `RecommendationPackage` (headline, summary, rationale) without inventing extra claims in the UI.

### 6. HITL Approve / Reject

- Approve → build `ApprovalDecision(approve)` with selected `option_id` → `execute_approved`.
- Reject → `reject_case` (or equivalent) → **no** SAP / project44 writes.
- Disable double-submit after a decision; show outcome banner.

### 7. Before / after + receipt

- Capture shipment snapshot before execute; show after mock SAP fields for the updated load.
- Display `ExecutionReceipt` / audit essentials (what changed, notification recorded or “no write on reject”).

### 8. Langfuse link

- Show case/run id and, when local/cloud host is known, a clickable URL to Langfuse Tracing (e.g. `LANGFUSE_HOST`) with a short “open traces” hint — not a full embedded dashboard.

### 9. Demo reset

- Safe “Reset demo fixtures” (or auto-restore after approve in session) so the canned walkthrough can be re-run without corrupting `sap_shipments.json` (follow Phase 2 smoke restore pattern).

### 10. Close

- Smoke: `streamlit run ui/app.py` walkthrough + optional thin CLI/UI smoke notes.
- Check off Phase 3 in `specs/roadmap.md` when [validation.md](validation.md) passes.

## Out of scope

- Formal EEDQ / per-agent metric runners (Phase 4)
- One-command demo packaging (Phase 5)
- Multi-user auth, work queues, live vendor APIs
- Redesigning Langfuse itself
- Non-Streamlit UI frameworks

## Done when

A coordinator can open Streamlit, run the canned Gulf/Houston case, review shipments/options/recommendation, approve or reject, see before/after + receipt (or clean reject), and jump to Langfuse — with [validation.md](validation.md) all required items passing.
