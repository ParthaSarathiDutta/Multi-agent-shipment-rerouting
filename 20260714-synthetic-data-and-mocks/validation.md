# Validation: Synthetic data and mocks (Phase 1)

Mark each item `[x]` when verified. Phase 1 succeeds only if required sections pass (Chroma may be waived).

## A. Fixture files

- [x] `data/weather_signals.json` exists and loads
- [x] `data/port_congestion.json` exists and loads
- [x] `data/project44_exceptions.json` exists and loads
- [x] `data/project44_slots.json` exists and loads
- [x] `data/sap_shipments.json` exists with ~40 shipments
- [x] `data/constraints.json` covers standard / hazmat / temp_controlled / oversized
- [x] `data/canned_scenario.json` defines the demo trigger signals
- [x] `data/ground_truth.json` lists affected shipment IDs and preferred option ranks

## B. Data quality / coherence

- [x] Records validate against Pydantic schemas (or documented extensions)
- [x] Canned scenario’s affected set is a subset of `sap_shipments.json`
- [x] At least one affected shipment is hazmat (or other constrained commodity)
- [x] Enough project44 slots exist to produce ≥3 options for affected loads without violating constraints
- [x] Constraint lists exclude at least one carrier that would otherwise look attractive (so filtering is demonstrable)

## C. Mock clients

- [x] `mocks/mock_tomorrow.py` (or equivalent) reads weather fixtures
- [x] `mocks/mock_portcast.py` reads port congestion fixtures
- [x] `mocks/mock_project44.py` reads exceptions/slots; can record a notification write to a local file/list
- [x] `mocks/mock_sap_tm.py` lists/gets shipments from fixtures
- [x] Constraints loader returns approved carriers by commodity
- [x] Mocks use `config.get_settings().data_path` (no hardcoded absolute vendor URLs)
- [x] Smoke script can print canned scenario + affected ground-truth IDs via mocks

## D. Generation path

- [x] Generator script exists **or** curated fixtures are documented as the accepted fallback
- [x] If Gemini was used: model is Gemini 3.1 Flash-Lite / `GEMINI_DATA_MODEL`
- [x] No real Tomorrow.io / Portcast / project44 / SAP network calls in mocks

## E. Optional ChromaDB

- [ ] Embeddings indexed with Gemini Embedding 2 **or**
- [x] Explicit waiver noted below (Phase 1 still passes)

## F. Roadmap closure

- [x] Roadmap: generate synthetic datasets — checked
- [x] Roadmap: canned scenario + ground truth — checked
- [x] Roadmap: mock API clients — checked
- [x] Roadmap: Chroma optional — checked or waived
- [x] Phase 2+ items remain unchecked

## Waivers / notes

- **Curated fixtures fallback:** `GEMINI_API_KEY` was not available at implementation time. Fixtures were authored via `scripts/generate_synthetic_data.py` (Pydantic-validated). Optional `--gemini` enriches narrative when a key is present.
- **ChromaDB waived:** No API key for Gemini Embedding 2. `scripts/index_chroma.py --index` is ready for later. Phase 2 can use filter-based impact matching.
- **Validation fix (2026-07-14):** `SHP-001` (hazmat) had current carrier `TEXASLINK`, which is not on the hazmat approved list. Corrected to `GULFHAUL`. TEXASLINK capacity failure still impacts `SHP-002`.

## Sign-off

| Field | Value |
|---|---|
| Feature | Phase 1 — Synthetic data and mocks |
| Branch | `feature/20260714-synthetic-data-and-mocks` |
| Date | 2026-07-14 |
| Result | **pass** (with Chroma + live-Gemini-generation waivers) |
| Reviewer | builder |
