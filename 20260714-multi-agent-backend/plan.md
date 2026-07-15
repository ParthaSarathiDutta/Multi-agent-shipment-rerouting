# Plan: Multi-agent backend (Phase 2)

Feature folder: `20260714-multi-agent-backend`  
Roadmap phase: **Phase 2 — Multi-agent backend**  
Branch: `feature/20260714-multi-agent-backend`

## Goal

Implement the full agent pipeline on Phase 1 mocks: detect the canned disruption, find affected shipments (Chroma + filters), rank constraint-safe reroutes, produce a plain-language recommendation via **Gemini 3.5 Flash-Lite**, and execute mock SAP / project44 writes **only after** approval — with **Langfuse** spans on every agent.

## Phase 2 checklist (from roadmap)

1. **Orchestrator** — case pipeline; no write before approval
2. **Impact Agent** — disruption → affected shipments (mock SAP + **Chroma**)
3. **Options Agent** — constraints + slots + cost ranking (top 3 per shipment)
4. **Recommendation Agent** — plain-language package via **Gemini 3.5 Flash-Lite** + Pydantic
5. **Execution Agent** — after approval: SAP update + project44 notify + audit
6. **Langfuse** — span every agent call (**required**)

## Prerequisites (before coding agents)

1. Create `.env` from `.env.example` with Gemini + Langfuse keys
2. `pip install -r requirements.txt`
3. Smoke: one Gemini generate + one embed call
4. `python scripts/index_chroma.py --index` populates `.chroma/`
5. Confirm Langfuse project accepts traces (`langfuse_enabled` true)

## Steps

### 1. Wire case context

- Load `canned_scenario.json` + signals via mocks.
- `CaseState`: case_id, events, shipments, options, package, approval, receipt.
- Reuse `schemas/` Pydantic models.

### 2. Impact Agent

- Ensure Chroma index is built (Gemini Embedding 2).
- Embed disruption summary; query collection `disruption_fixtures`.
- Intersect/rank with mock SAP filter helpers; return affected `Shipment` list.

### 3. Options Agent

- Per affected shipment: slots → constraint filter → delay-vs-reroute score → top **3** `RerouteOption`.
- Zero constraint violations.

### 4. Recommendation Agent

- Call Gemini 3.5 Flash-Lite for plain-language fields.
- Validate `RecommendationPackage` with Pydantic; refuse invented carriers/costs.
- Fail fast if `GEMINI_API_KEY` missing.

### 5. Orchestrator + HITL gate

- Sequence: Impact → Options → Recommendation → **stop** → Execution on approve.
- API: `run_until_recommendation(...)` and `execute_approved(approval)`.
- Reject: no writes.

### 6. Execution Agent

- Require approve + `selected_option_id`.
- Guarded SAP + project44 writes; `ExecutionReceipt` + audit log.

### 7. Langfuse

- Span/generation per agent; attach case_id.
- Smoke fails if Langfuse keys missing (Phase 2 policy).

### 8. Smoke + close

- End-to-end canned case; check Impact vs ground truth; mark roadmap Phase 2 done when validation passes.

## Out of scope

- Streamlit UI (Phase 3)
- Full EEDQ suite (Phase 4)
- Live vendor APIs

## Done when

Canned case runs with Gemini recommendations, Chroma-assisted impact, Langfuse traces, HITL-gated writes, and [validation.md](validation.md) passes.
