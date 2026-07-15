# Validation: Demo hardening (Phase 5)

Mark each item `[x]` when verified. Phase 5 succeeds only if required sections pass.

## A. One-command / demo path

- [x] Documented entrypoint exists from repo root (script and/or Make target)
- [x] Path checks or clearly reports missing Gemini / env issues before the demo starts
- [x] Demo fixtures can be reset as part of prep (or documented adjacent step)
- [x] Streamlit coordinator UI is reachable via the documented flow
- [x] README points to this path as the primary way to run the live demo

## B. Langfuse walkthrough

- [x] Short walkthrough exists (where to login, Tracing, what to highlight per agent)
- [x] Local Langfuse host documented (`http://localhost:3000`)
- [x] After a canned-case run, traces/spans for agent steps are visible (or waiver if stack down)
- [x] UI technical/Langfuse link remains consistent with the walkthrough host

## C. Eval / scores in the demo story

- [x] `scripts/eval_phase4.py` (or wrapper) prints per-agent metrics + EEDQ + TTAR for `CASE-GULF-HOU-001`
- [x] Score command is discoverable from the demo path / README (not only buried in Phase 4 notes)
- [x] Roadmap “eval script …” item satisfied via this integration

## D. Talk track

- [x] Written talk track covers mission → agents → UI approve → safe execute → scores
- [x] Language suitable for a non-technical client audience
- [x] Presenter can follow it without inventing the story mid-demo

## E. Roadmap / hygiene

- [x] All Phase 5 checklist items in `specs/roadmap.md` checked off
- [x] Deferred items / non-goals unchanged (no live vendor APIs claimed)

## Waivers / notes

- Verified `./scripts/run_demo.sh` prep path (Gemini OK, fixture reset, Langfuse health 200, next-step printout).
- `make help` lists `demo` / `ui` / `scores` / `langfuse`.
- Scores still implemented by Phase 4 (`scripts/eval_phase4.py`); Phase 5 wires discovery via `--scores` / `make scores`.
- Talk track: `docs/demo_talk_track.md`. Langfuse clicks: `docs/demo_langfuse.md`.

## Sign-off

| Field | Value |
|---|---|
| Feature | Phase 5 — Demo hardening |
| Branch | `feature/20260715-demo-hardening` |
| Date | 2026-07-15 |
| Result | **pass** |
| Reviewer | builder |
