# Validation: Coordinator UI (Phase 3)

Mark each item `[x]` when verified. Phase 3 succeeds only if required sections pass.

## A. App shell

- [x] `streamlit run ui/app.py` launches without import errors from repo root
- [x] Placeholder copy is gone; page presents a real coordinator workflow
- [x] UI uses Phase 2 orchestrator APIs (no duplicate Impact/Options/Recommendation/Execution logic in Streamlit)

## B. Disruption case view

- [x] Shows case id for the canned scenario (`CASE-GULF-HOU-001`)
- [x] Communicates what happened, severity, and signal sources (weather / port / carrier as applicable)
- [x] Status reflects awaiting decision vs decided / executed

## C. Affected shipments

- [x] Table lists Impact-affected shipments
- [x] Includes commodity / special flags, current route/carrier, and delay risk or impact rationale where available
- [x] Hazmat (or other critical) loads from the demo set are visible when present in Impact output

## D. Ranked options

- [x] Shows ranked options with cost, ETA/delay-related fields, and constraint notes
- [x] At most top-3 style depth consistent with backend
- [x] Coordinator can select an option for approval (default aligns with package top option)

## E. Recommendation package

- [x] Plain-language headline / summary / rationale from `RecommendationPackage` are displayed
- [x] UI does not invent carriers, costs, or ETAs beyond package + options data

## F. HITL Approve / Reject

- [x] **Approve** runs Execution only with a validated approval + selected option id
- [x] **Reject** performs no mock SAP / project44 writes
- [x] Controls prevent accidental double-submit after a decision
- [x] User sees a clear success or reject outcome

## G. Before / after + receipt

- [x] Approve path shows before vs after shipment fields for the updated load
- [x] Execution receipt (or equivalent audit summary) is visible on approve
- [x] Reject path clearly states that systems were not updated

## H. Langfuse + demo hygiene

- [x] UI shows a Langfuse host link and/or run/case identifier suitable for a live demo
- [x] Demo can be re-run without permanently corrupting `sap_shipments.json` (reset or restore documented)

## I. Roadmap

- [x] All Phase 3 checklist items in `specs/roadmap.md` checked off
- [x] Phase 4+ items remain unchecked

## Waivers / notes

- Verified via `scripts/smoke_phase3.py` (helpers + reject/approve/reset) and Streamlit `AppTest` landing render.
- Manual UI: `streamlit run ui/app.py` → **Prepare recommendation** → Approve or Hold → **Start over**.
- Baseline fixtures: `data/sap_shipments.baseline.json` + `mocks/demo_reset.py`.
- UX posture: coordinator decision workspace (plain language, guided steps). Langfuse is optional under “Technical details,” not the product UI.
- Multi-angle polish (ops UX / visual / decision-flow): one-load scope honesty, compare table, pre-approve preview, override warning, case resolution lists, human city/carrier labels, cooler ops visual system.

## Sign-off

| Field | Value |
|---|---|
| Feature | Phase 3 — Coordinator UI |
| Branch | `feature/20260714-coordinator-ui` |
| Date | 2026-07-14 |
| Result | **pass** |
| Reviewer | builder |
