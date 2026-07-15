# Changelog

Client-friendly progress notes for daily updates. Newest dates first.

## 2026-07-15

- Packaged the full demo so a presenter can start the Gulf / Houston walkthrough with one clear command and open the coordinator review screen reliably.
- Added a short client talk track: mission → prepared recommendation → approve or hold → safe update → quality scores.
- Documented how to show the behind-the-scenes run log during a live meeting without putting that complexity on the coordinator.
- Made quality scores easy to print as part of the same demo path (not only a separate build step).
- Added quality scores for the Gulf / Houston demo so we can show how well the system performed — not just that it ran.
- Scores cover finding the right affected shipments, ranking safe reroute options, writing a trustworthy recommendation, and applying changes only after approval.
- A single overall quality score summarizes whether the package was safe, correct, and ready for a coordinator to act on.
- Measured how quickly the system prepares a recommendation package for review (about 10 seconds on the demo case).

## 2026-07-14

- Delivered a coordinator review screen for the Gulf / Houston disruption: see what happened, which loads are at risk, and a plain-language recommendation.
- Coordinators can compare reroute options, approve one change, or hold with no updates — and see a clear before/after confirmation when something is applied.
- Clarified that one approval updates one shipment in this walkthrough, and listed any loads that remain at risk afterward.
- Added a simple reset so the demo story can be replayed without leaving sample shipment records in a changed state.
- Completed the core decision pipeline: the system can spot which shipments a disruption hits, propose safer reroutes, and explain the recommendation in plain language.
- Human approval is required before any shipment record is updated or a carrier notification is recorded — reject leaves everything unchanged.
- Demo walkthrough works end-to-end on the Gulf / Houston story, with all expected affected shipments identified.
- Added run visibility so we can show what each step did during a live demo (local review UI for the team).
- Captured a short list of future enhancement ideas (per-shipment approve, “what if” exploration, more disruption stories) for client discussion — not part of the current build.
- Set up the project foundation: goals, tech choices, and a clear build plan the team can follow.
- Built the starter application structure so future features have a place to live (including the coordinator review screen shell).
- Added sample logistics data that looks like real operations data (shipments, weather alerts, port congestion, and carrier availability) — no live vendor systems required yet.
- Wired in safe “practice” connections to that sample data so the system can read shipments and signals, and can only make changes after an explicit approval step.
- Defined a demo story (Gulf weather + Houston port congestion) with a known set of affected shipments, so we can show a realistic disruption walkthrough in upcoming meetings.
- Confirmed the first two build stages are complete and merged into the main line of work.
