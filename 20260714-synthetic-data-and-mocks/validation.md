# Validation: Synthetic data and mocks (Phase 1)

Mark each item `[x]` when verified. Phase 1 succeeds only if required sections pass (Chroma may be waived).

## A. Fixture files

- [ ] `data/weather_signals.json` exists and loads
- [ ] `data/port_congestion.json` exists and loads
- [ ] `data/project44_exceptions.json` exists and loads
- [ ] `data/project44_slots.json` exists and loads
- [ ] `data/sap_shipments.json` exists with ~40 shipments
- [ ] `data/constraints.json` covers standard / hazmat / temp_controlled / oversized
- [ ] `data/canned_scenario.json` defines the demo trigger signals
- [ ] `data/ground_truth.json` lists affected shipment IDs and preferred option ranks

## B. Data quality / coherence

- [ ] Records validate against Pydantic schemas (or documented extensions)
- [ ] Canned scenario’s affected set is a subset of `sap_shipments.json`
- [ ] At least one affected shipment is hazmat (or other constrained commodity)
- [ ] Enough project44 slots exist to produce ≥3 options for affected loads without violating constraints
- [ ] Constraint lists exclude at least one carrier that would otherwise look attractive (so filtering is demonstrable)

## C. Mock clients

- [ ] `mocks/mock_tomorrow.py` (or equivalent) reads weather fixtures
- [ ] `mocks/mock_portcast.py` reads port congestion fixtures
- [ ] `mocks/mock_project44.py` reads exceptions/slots; can record a notification write to a local file/list
- [ ] `mocks/mock_sap_tm.py` lists/gets shipments from fixtures
- [ ] Constraints loader returns approved carriers by commodity
- [ ] Mocks use `config.get_settings().data_path` (no hardcoded absolute vendor URLs)
- [ ] Smoke script can print canned scenario + affected ground-truth IDs via mocks

## D. Generation path

- [ ] Generator script exists **or** curated fixtures are documented as the accepted fallback
- [ ] If Gemini was used: model is Gemini 3.1 Flash-Lite / `GEMINI_DATA_MODEL`
- [ ] No real Tomorrow.io / Portcast / project44 / SAP network calls in mocks

## E. Optional ChromaDB

- [ ] Embeddings indexed with Gemini Embedding 2 **or**
- [ ] Explicit waiver noted below (Phase 1 still passes)

## F. Roadmap closure

- [ ] Roadmap: generate synthetic datasets — checked
- [ ] Roadmap: canned scenario + ground truth — checked
- [ ] Roadmap: mock API clients — checked
- [ ] Roadmap: Chroma optional — checked or waived
- [ ] Phase 2+ items remain unchecked

## Waivers / notes

_Pending implementation._

## Sign-off

| Field | Value |
|---|---|
| Feature | Phase 1 — Synthetic data and mocks |
| Branch | `feature/20260714-synthetic-data-and-mocks` |
| Date | 2026-07-14 |
| Result | _Pending_ |
| Reviewer | |
