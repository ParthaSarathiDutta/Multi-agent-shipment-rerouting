# Demo talk track — Gulf / Houston disruption

**Audience:** non-technical clients and ops stakeholders  
**Story:** one Gulf weather + Port of Houston congestion case  
**Time:** ~10–15 minutes with optional scores + run log

---

## 1. Mission (30–60 seconds)

Today’s disruption coordinator juggles weather alerts, port congestion, and carrier problems, then hunts for affected shipments and updates records by hand.

**This demo shows a different job:** the system prepares a ready-to-act reroute package; **you stay the decision maker**. Nothing changes in shipment or carrier records until you approve.

---

## 2. Agents — what prepared the package (1–2 minutes)

Without naming every tool, explain the sequence:

1. **Impact** — given the alerts, which shipments are at risk (including hazmat / special loads).
2. **Options** — safer reroutes that already respect approved-carrier rules, ranked by delay risk vs reroute cost.
3. **Recommendation** — the same facts rewritten in plain language for a coordinator.

Optional technical aside: we can later open the run log (Langfuse) to show each step’s timing.

---

## 3. Coordinator UI — review (3–5 minutes)

Open [http://localhost:8501](http://localhost:8501) (after `./scripts/run_demo.sh --ui` or `make ui`).

Walk the screen:

1. What happened (weather + port + carrier signals).
2. What is at risk (loads, lanes, delay exposure).
3. Compare options (costs / ETA / rules).
4. Recommended action in plain language.

**Say clearly:** approving updates **one** shipment in this walkthrough; other loads may still be listed as at risk.

---

## 4. Approve or hold — safe execute (2 minutes)

- **Approve this reroute** → updates the selected shipment’s carrier/route and records a carrier notification. Show before / after.
- **Hold — change nothing** → prove that reject leaves every record unchanged.

Human approval is the gate. The system does not write on its own.

---

## 5. Scores — prove quality (2 minutes, optional)

After the walkthrough (or in a second window):

```bash
make scores
# or: ./scripts/run_demo.sh --scores
# or: python scripts/eval_phase4.py
```

What to highlight (keep it simple):

- Did we find the right affected shipments?
- Were reroute options constraint-safe and well ranked?
- Was the recommendation faithful and clear?
- Did approve write exactly what was chosen — and did hold write nothing?
- One overall **decision quality** number (EEDQ) plus how fast the package was ready (TTAR).

---

## Opener / closer lines

**Open:** “We’re going to walk a real-shaped disruption from alert to human decision — without connecting to live carrier systems.”

**Close:** “The coordinator stays in control; the system does the gathering and drafting; we can show both the decision screen and the quality of that decision.”

---

## Presenter checklist

- [ ] `./scripts/run_demo.sh` (or `make demo`) — Gemini key OK, fixtures reset  
- [ ] Between back-to-back runs: `./scripts/run_demo.sh --check` or `make reset`  
- [ ] Optional: `make langfuse` — traces ready  
- [ ] UI at http://localhost:8501  
- [ ] Talk this file; Langfuse detail in `docs/demo_langfuse.md`  
- [ ] Optional: `make scores` after the story  
