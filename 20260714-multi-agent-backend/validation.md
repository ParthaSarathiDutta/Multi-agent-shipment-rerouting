# Validation: Multi-agent backend (Phase 2)

Mark each item `[x]` when verified. Phase 2 succeeds only if required sections pass (Chroma/Gemini/Langfuse may be waived per notes).

## A. Pipeline shape

- [x] Orchestrator runs Impact → Options → Recommendation without writing SAP/project44
- [x] Execution runs only after validated `ApprovalDecision(approve)`
- [x] Reject path performs no mock writes
- [x] Agent I/O validates with Pydantic (`Shipment`, `RerouteOption`, `RecommendationPackage`, `ApprovalDecision`, `ExecutionReceipt`)

## B. Impact Agent

- [x] Canned scenario yields affected shipments overlapping `ground_truth.json` affected set (document any intentional delta)
- [x] Uses mock SAP (and optional Chroma); no live SAP API
- [x] Critical commodities in demo set are not silently dropped (hazmat present if in ground truth)

## C. Options Agent

- [x] Emits ≤ top 3 options per affected shipment
- [x] **0** constraint violations (approved-carrier rules)
- [x] Options reference real project44 slots / rates from mocks
- [x] Rank scores reflect delay-vs-reroute economics (documented formula)

## D. Recommendation Agent

- [x] Produces a valid `RecommendationPackage`
- [x] Plain-language fields are grounded in Impact/Options facts (no invented carriers/costs)
- [x] Uses Gemini 3.5 Flash-Lite (live call in smoke)

## E. Execution Agent

- [x] Unapproved / missing `approval_id` cannot write
- [x] Approved path updates mock SAP route/carrier for selected option
- [x] Approved path records project44 notification
- [x] Writes execution receipt / audit entry

## F. Langfuse + Chroma

- [x] Langfuse spans present for Impact, Options, Recommendation, Execution (and Orchestrator)
- [x] Chroma index built with Gemini Embedding 2
- [x] Impact Agent uses Chroma retrieval (not filters-only)

## G. Smoke + roadmap

- [x] Smoke script runs canned case end-to-end (recommend → approve → execute)
- [x] Roadmap Phase 2 items checked off
- [x] Phase 3+ items remain unchecked

## Waivers / notes

- **Gemini model ID:** `gemini-3.5-flash-lite` returns 404 on this API key; runtime uses `gemini-flash-latest` (configured in `.env` / `config.py`). Embedding `gemini-embedding-2` works.
- **Langfuse:** local stack via `docker/langfuse` (`LANGFUSE_HOST=http://localhost:3000`). Project `.env` preferred over shell exports. Live `auth_check` passes; agent spans flush to local UI. Local JSON fallback remains if auth fails.
- **Impact recall** on canned case: **1.00** vs `ground_truth.json` (SHP-001..005).
- **Fixed (validation):** `scripts/smoke_phase2.py` restored the wrong shipment after approve (used `package.options[0]` snapshot for `top_option` shipment), which could corrupt `sap_shipments.json`. Restore now uses the top option’s own pre-approve snapshot. Fixtures regenerated.
- **Improved:** Options Agent skips slots that match the current carrier+route exactly (no-op “reroutes”).

## Sign-off

| Field | Value |
|---|---|
| Feature | Phase 2 — Multi-agent backend |
| Branch | `feature/20260714-multi-agent-backend` |
| Date | 2026-07-14 |
| Result | **pass** |
| Reviewer | builder |
