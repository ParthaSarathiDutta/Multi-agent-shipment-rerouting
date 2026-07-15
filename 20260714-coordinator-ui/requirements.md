# Requirements: Coordinator UI (Phase 3)

## Context

Next roadmap phase after Phase 2 ([specs/roadmap.md](../specs/roadmap.md)):

> Phase 3 — Coordinator UI (parity with backend)

Delivers the mission success criterion in [specs/Mission.md](../specs/Mission.md): *a non-technical coordinator can read and act on a plain-language package in the UI*, with **no writes without approval**. UI framework locked to **Streamlit** in [specs/Techstack.md](../specs/Techstack.md) — “UI is as important as the backend.”

## Scope (in)

1. Full Streamlit coordinator experience replacing `ui/app.py` placeholder
2. Views for: disruption case, affected shipments, ranked options, recommendation package
3. Approve / Reject HITL calling Phase 2 orchestrator APIs only
4. Before/after mock SAP state + execution receipt (approve path); clear no-write messaging on reject
5. Light Langfuse host / run-id display for demo storytelling
6. Demo-safe fixture reset so the canned case can be repeated

## Scope (out)

- Phase 4 evaluation dashboards / EEDQ scoring UI
- Phase 5 one-click packaging and talk-track docs
- Building a second UI stack (React, etc.)
- Multi-case catalog beyond the canned demo (optional stretch only if time remains)
- Editing Langfuse, regenerating synthetic datasets, or changing agent ranking logic (except UI selection of an existing option id)

## Decisions

| Topic | Decision |
|---|---|
| Feature unit | Entire Phase 3 |
| Folder / branch | `20260714-coordinator-ui` / `feature/20260714-coordinator-ui` |
| UI framework | **Streamlit** only |
| Backend coupling | Call `run_until_recommendation` / `execute_approved` / `reject_case`; no reimplemented agents in UI |
| Primary case | `CASE-GULF-HOU-001` (Gulf weather + Houston congestion) |
| Option selection | Coordinator may pick among ranked options; default = package `top_option_id` |
| Writes | Only via Execution Agent after validated `ApprovalDecision` |
| Observability | Show Langfuse base URL + case/run identifier; do not embed full Langfuse UI |
| Parity bar | Every Phase 3 roadmap checkbox visible and usable in one walkthrough |
| Layout posture | Operational coordinator tool — clear hierarchy, one job per section; avoid dashboard clutter |

## Locked tech (must honor)

- Streamlit HITL UI
- Synthetic / mock data only (no live SAP / project44 / weather vendors)
- Pydantic models for approvals and packages
- Human approval before mock writes
- Gemini / Chroma / Langfuse remain backend concerns; UI consumes their results

## Setup required before implement

1. Phase 2 smoke still passes (`python scripts/smoke_phase2.py`)
2. `streamlit` installed from `requirements.txt`
3. `.env` with Gemini key; Langfuse local stack up if demo link should resolve (`docker/langfuse`)
4. Prefer running Streamlit from repo root so imports resolve (`streamlit run ui/app.py`)

## Open questions

1. **Multi-case picker:** default **out** — canned case only unless we explicitly pull it in as a stretch.
2. **Visual density:** prefer a single scrolling review page (case → shipments → options → recommendation → actions → receipt) over multi-page navigation, unless Streamlit performance forces tabs.

## Acceptance intent

A non-technical ops coordinator can complete the Gulf/Houston demo in Streamlit without using the CLI: understand what happened, see who is affected, compare options, read the recommendation, approve or reject, and confirm either a safe execution receipt with before/after shipment state or that nothing was written on reject — with a visible Langfuse pointer for the live demo.
