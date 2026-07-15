# MVP clarification

**Date:** 2026-07-14  
**Purpose:** Are we ready to call this an MVP for client demo, or do we still need decisions?

## Verdict

The core MVP is sufficient for the demo story. We can already walk a coordinator from disruption → affected shipments → ranked options → plain-language recommendation → approve/reject → safe update (or no change on reject).

What is not yet MVP-complete is the “prove quality with scores” layer and one-click demo polish. Those need a short client/team clarification before we treat them as in or out of scope for the next meeting.

## What the MVP already covers

- Multi-source disruption signals (sample data) — Done
- Find affected shipments — Done
- Constraint-aware ranked reroutes — Done
- Plain-language recommendation for a coordinator — Done
- Human must approve before any shipment/carrier update — Done
- Coordinator review screen (end-to-end walkthrough) — Done
- One clear demo story (Gulf / Houston) — Done

Out of scope by design: live vendor systems, fully automatic writes, 45,000-shipment scale, multi-user enterprise queue.

## Gaps vs a complete roadmap MVP

1. Quality scores (Phase 4) — designed but not finished
2. Demo hardening (Phase 5) — one-command run path, talk track, score printout still open
3. Single story only — enough for first walkthrough; more stories optional

## Clarifications needed from the client / team

1. Is a live walkthrough enough for MVP, or must we also show quality scores? Recommend: walkthrough = MVP; scores = follow-on unless required now.
2. Is one disruption story enough, or do they want a second example? Recommend: one story for MVP.
3. Approve whole case vs one shipment at a time? Current: case-level. Per-shipment is future.
4. How much behind-the-scenes visibility in the meeting? Recommend: keep coordinator screen simple.
5. Confirm non-goals still hold — no live SAP/carrier connections; no automatic writes without a person.

## Suggested next-meeting stance

- Position current build as the MVP demo: full human-in-the-loop decision loop on sample data.
- Ask yes/no on scores and second scenarios before starting that work.
- Keep improvement ideas as a separate “later” list — not mixed into MVP scope.
