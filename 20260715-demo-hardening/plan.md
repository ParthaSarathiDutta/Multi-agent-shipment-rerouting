# Plan: Demo hardening (Phase 5)

Feature folder: `20260715-demo-hardening`  
Roadmap phase: **Phase 5 — Demo hardening**  
Branch: `feature/20260715-demo-hardening`

## Goal

Make the Gulf/Houston disruption story **demo-ready in one path**: start backend + coordinator UI reliably, walk Langfuse traces without confusion, print Phase 4 scores (EEDQ + TTAR) as part of the live story, and ship a short talk track from mission → agents → approve → safe execute → scores.

## Phase 5 checklist (from roadmap)

1. One-command / one-click demo path (backend + UI)
2. Langfuse dashboard walkthrough ready
3. Eval script that prints per-agent metrics + EEDQ for the canned scenario
4. Talk track: mission → agents → UI approve → safe execute → scores

## Prerequisites

1. Phases 0–4 on `main` (agents, Streamlit UI, `scripts/eval_phase4.py`, local Langfuse docker)
2. `.env` with `GEMINI_API_KEY`; local Langfuse keys + `LANGFUSE_HOST=http://localhost:3000`
3. Chroma index available (`scripts/index_chroma.py --index`) for Impact retrieval
4. Fixture baseline present (`data/sap_shipments.baseline.json`)

## Steps

### 1. One-command demo path

- Add a top-level entry (e.g. `scripts/run_demo.sh` and/or `Makefile` targets / documented `python` + `streamlit` wrapper) that:
  - Checks critical env (Gemini; warns on Langfuse)
  - Optionally starts / verifies local Langfuse (`docker/langfuse`)
  - Resets demo fixtures
  - Prints how to open Streamlit (`streamlit run ui/app.py`) and optional eval
- Prefer **one shell command** from repo root; document Windows note if needed.
- Do not rebuild agents — wrap existing entrypoints (`demo.py`, Streamlit, eval).

### 2. Langfuse walkthrough pack

- Short operator guide (in `docker/langfuse/README.md` or `docs/demo_langfuse.md`): login → Tracing → find latest case spans → what each agent shows.
- Confirm UI “Technical details” link still points at local host.
- Smoke: after a recommend/approve run, at least one parent span / agent spans visible.

### 3. Wire eval into the demo story

- Phase 4 already has `scripts/eval_phase4.py` — keep as the score printer.
- Integrate into one-command path as an optional step or post-demo “show scores” target (e.g. `make scores` / `./scripts/run_demo.sh --scores`).
- Mark roadmap item done once discoverable from the demo path + README.

### 4. Talk track

- Write a concise talk track (markdown under feature folder or `NextMeetingAgendas/` / `docs/demo_talk_track.md`) covering:
  1. Mission (coordinator decides; system prepares)
  2. Agents (Impact → Options → Recommendation)
  3. UI approve / hold
  4. Safe execute (or no write on hold)
  5. Scores (EEDQ / TTAR high level — no jargon dump)
- Keep audience **non-technical**; link technical depth to Langfuse + eval script.

### 5. README / runbook polish

- Update root `README.md` with the one-command path and talk-track pointer.
- Ensure Phase 5 checklist in `specs/roadmap.md` can be checked when validation passes.

## Out of scope

- New agents, live vendor APIs, multi-user auth
- Per-shipment multi-approve / what-if (see `improvement.md`)
- Redesigning Streamlit UX beyond demo-path convenience
- Changing EEDQ formulas (Phase 4 owns metrics)

## Done when

Someone unfamiliar with the repo can run one documented command, open the coordinator UI, complete the Gulf/Houston walkthrough, optionally open Langfuse and print scores, following the talk track — and [validation.md](validation.md) required items pass.
