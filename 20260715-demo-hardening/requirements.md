# Requirements: Demo hardening (Phase 5)

## Context

Next roadmap phase after Phase 4 ([specs/roadmap.md](../specs/roadmap.md)):

> Phase 5 — Demo hardening

Closes the Mission.md demo posture: synthetic data, strong UI + backend parity, and a **timed build that demonstrates the full human-in-the-loop loop end to end** — including observability and measurable scores — without live vendor systems ([specs/Techstack.md](../specs/Techstack.md)).

Phases 0–4 already deliver the pipeline, coordinator UI, Langfuse instrumentation, and `scripts/eval_phase4.py`. Phase 5 packages those into a **reliable live-demo experience**.

## Scope (in)

1. One-command / clearly documented demo start path (prep checks + Streamlit launch guidance; optional Langfuse up; optional scores)
2. Langfuse walkthrough notes for the live demo (local stack)
3. Discoverable use of existing eval script as the score printer for the canned case
4. Written talk track: mission → agents → UI approve → safe execute → scores
5. README / runbook updates so a presenter can execute without tribal knowledge

## Scope (out)

- Changing Impact / Options / Recommendation / Execution logic except demo wrappers
- Full Streamlit redesign
- Cloud Langfuse migration (local remains primary)
- Multi-scenario demo packs beyond `CASE-GULF-HOU-001`
- Deploying Streamlit to production hosting

## Decisions

| Topic | Decision |
|---|---|
| Feature unit | Entire Phase 5 |
| Folder / branch | `20260715-demo-hardening` / `feature/20260715-demo-hardening` |
| Primary case | `CASE-GULF-HOU-001` (Gulf / Houston) |
| One-command form | Shell script and/or Make targets from repo root (no new UI framework) |
| Eval script | Reuse `scripts/eval_phase4.py`; surface it in the demo path |
| Langfuse | Local `docker/langfuse`; walkthrough doc required; cloud optional note only |
| Talk track location | Markdown accessible for meetings (e.g. `docs/` or `NextMeetingAgendas/`) |
| Audience | Presenter + non-technical client for talk track; operator for runbook |

## Locked tech (must honor)

- Streamlit HITL coordinator UI
- Synthetic / mock data only
- Human approval before mock writes
- Langfuse for tracing; Gemini judge for scores already in Phase 4
- No live SAP / project44 / weather vendor APIs

## Setup required before implement

1. Phase 4 eval still green: `python scripts/eval_phase4.py`
2. Streamlit: `streamlit run ui/app.py`
3. Optional: `docker compose -f docker/langfuse/docker-compose.yml up -d` healthy
4. `.env` with Gemini (+ Langfuse localhost keys)

## Open questions

1. **Strict one-click vs one-command?** Prefer one shell command that prepares the environment and prints next steps; auto-opening the browser is optional (Streamlit already can). Confirm during implement if `make demo` should also spawn Streamlit in the foreground.
2. **Scores in the live talk vs after?** Recommend: optional mid-demo print *or* after UI walkthrough; talk track covers both.

## Acceptance intent

A presenter can start the Gulf/Houston demo with one documented command, guide a client through the coordinator screen (approve or hold), optionally show Langfuse agent steps and printed EEDQ/TTAR scores, and follow a short talk track — without ad-hoc terminal archaeology.
