# Plan: Synthetic data and mocks (Phase 1)

Feature folder: `20260714-synthetic-data-and-mocks`  
Roadmap phase: **Phase 1 — Synthetic data and mocks**  
Branch: `feature/20260714-synthetic-data-and-mocks`

## Goal

Populate `data/` with coherent synthetic fixtures (weather, port congestion, project44, SAP shipments, constraints), seed one canned disruption case with ground-truth labels, and implement mock API clients that read/write those fixtures — so Phase 2 agents can run without live vendor APIs.

## Phase 1 checklist (from roadmap)

1. Generate synthetic datasets with **Gemini 3.1 Flash-Lite** (or curated fallback if no API key)
2. Seed one canned disruption scenario with labeled ground truth
3. Implement mock API clients over JSON fixtures
4. Optionally embed fixture docs into **ChromaDB** with **Gemini Embedding 2**

## Steps

### 1. Define fixture contracts

- Map each file to existing Pydantic schemas in `schemas/models.py` where applicable.
- Target files under `data/`:
  - `weather_signals.json`
  - `port_congestion.json`
  - `project44_exceptions.json`
  - `project44_slots.json`
  - `sap_shipments.json` (~40 loads)
  - `constraints.json`
  - `ground_truth.json` (affected shipment IDs + preferred option ranks for the canned case)
  - `canned_scenario.json` (which signals fire the demo)

### 2. Generate or author synthetic data

- Preferred: script `scripts/generate_synthetic_data.py` using **Gemini 3.1 Flash-Lite** via config settings.
- Validate all generated records with Pydantic before writing JSON.
- Fallback: hand-authored fixtures that still satisfy schemas and the canned scenario narrative (Gulf weather + Houston congestion).
- Keep volumes demo-sized: ~40 shipments, 3–5 clearly affected, 2–3 weather events, 4–5 ports, enough slots/rates for top-3 options.

### 3. Canned scenario + ground truth

- One primary story, e.g. hurricane / Gulf corridor + Port of Houston congestion (+ optional carrier exception).
- Label:
  - `affected_shipment_ids`
  - per-shipment preferred `option_id` ranking (for later NDCG / CSRQ)
- Store in `data/ground_truth.json` and reference from `data/canned_scenario.json`.

### 4. Mock API clients

Implement under `mocks/`:

| Module | Behavior |
|---|---|
| `mock_tomorrow.py` | Read weather signals; list / get by id |
| `mock_portcast.py` | Read port congestion scores / wait times |
| `mock_project44.py` | Exceptions, slots/rates; append notifications on write |
| `mock_sap_tm.py` | List/get shipments; update route/carrier only when caller supplies approval context later (Phase 2) — for Phase 1 expose read + guarded write helpers |
| `constraints.py` | Load approved-carrier lists by commodity |

All mocks load from `settings.data_path`. No network calls.

### 5. Optional ChromaDB indexing

- If Gemini embedding key available: script or module to embed shipment/signal summaries into Chroma at `CHROMA_PATH`.
- If skipped: document waiver in [validation.md](validation.md); Phase 2 Impact Agent can use filters only.

### 6. Close Phase 1

- Walk [validation.md](validation.md).
- Check off Phase 1 items in `specs/roadmap.md` (mark Chroma optional item only if done or waived).
- Leave agent logic and Streamlit screens to Phase 2 / 3.

## Out of scope

- Orchestrator / Impact / Options / Recommendation / Execution business logic
- Full coordinator UI
- Langfuse spans (beyond optional light logging if trivial)
- Live Tomorrow.io / Portcast / project44 / SAP APIs

## Done when

Fixtures + mocks are usable end-to-end by a simple smoke script, ground truth exists for the canned case, and [validation.md](validation.md) passes.
