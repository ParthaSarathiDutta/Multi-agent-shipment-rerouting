# Possible improvements (for discussion)

This note is separate from the project specs and roadmap. It lists **future improvement ideas** only — nothing here is committed work, and none of these items are in the current build plan unless we choose them later.

Audience: clients and stakeholders who want to see how the disruption-response system could grow after the core demo.

---

## 1. Show the “why” behind every recommendation

**Idea:** Next to each affected shipment and reroute option, show a short plain-language explanation of *why* it appeared — which weather or port alert applied, which carrier rules were checked, and where the cost or timing numbers came from.

**Client value:** Coordinators can trust the package faster because they can verify the reasoning instead of taking a summary on faith.

---

## 2. Approve or reject shipment by shipment

**Idea:** Instead of accepting or rejecting the whole case at once, let the coordinator approve some shipments, hold others, and reject the rest. Only approved items would update shipment records and notify carriers.

**Client value:** Matches how operations teams actually work during a disruption, and keeps a strong human control gate without forcing an all-or-nothing decision.

---

## 3. “What if” exploration before committing

**Idea:** After recommendations appear, let the coordinator try simple adjustments — for example, exclude a carrier, prefer the earliest arrival, or tighten rules for hazmat loads — and refresh the options and wording *before* anything is written to shipment systems.

**Client value:** Turns the review screen into a decision tool, not a static report. The human stays in charge; the system re-prepares options on demand.

---

## 4. More disruption stories with quality scoring

**Idea:** Add several labeled demo scenarios beyond the Gulf / Houston story (weather-only, port-only, carrier capacity issues, conflicting alerts, and a “must not miss” hazmat case). Score each run so we can see when quality slips.

**Client value:** Proves the system holds up across different disruption types, not only one rehearsed walkthrough — useful for demos, training, and ongoing confidence.

---

## 5. Clearer handling when signal sources disagree

**Idea:** When weather, port congestion, and carrier exception feeds tell different stories, surface a confidence note and call out the conflict before recommendations are finalized.

**Client value:** Reflects a real operations pain point — reconciling disagreeing systems — and helps coordinators judge how firm or tentative a recommendation package should be.

---

## 6. Learn from past coordinator choices (without auto-writing)

**Idea:** Remember approve / reject / override patterns from earlier cases and use them to gently bias future rankings and wording for similar disruptions. Fresh human approval would still be required before any shipment update.

**Client value:** Recommendations get closer to how your team prefers to act over time, while the safety rule stays the same: no automatic writes to systems of record.

---

## Suggested priority (if we only pick a few)

| Priority | Improvement | Why start here |
|---|---|---|
| Highest | #1 Explain the “why” | Builds trust in every review |
| Highest | #2 Approve per shipment | Matches real coordinator workflow |
| Highest | #4 More scenarios + scoring | Shows reliability beyond one demo |
| Strong demo moment | #3 What-if exploration | Memorable live walkthrough |
| Strong differentiator | #5 Conflict between sources | Speaks to multi-system ops reality |
| Stretch | #6 Preference memory | Shows learning without losing human control |

---

## Note

These ideas sit **outside** the original mission, tech choices, and roadmap documents on purpose. They are optional next steps for stakeholder discussion — not requirements for the current demo build.
