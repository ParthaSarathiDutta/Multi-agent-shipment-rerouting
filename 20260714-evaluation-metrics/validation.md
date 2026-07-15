# Validation: Evaluation metrics (Phase 4)

Mark each item `[x]` when verified. Phase 4 succeeds only if required sections pass.

## A. Harness

- [x] Eval entrypoint runs for canned case `CASE-GULF-HOU-001` without unhandled exceptions
- [x] Approve and reject paths are covered where needed for SWE / PolicyHoldCredit
- [x] Fixtures restored after write tests (demo baseline intact)

## B. Impact — Shipment Impact F1

- [x] Precision / recall / F1 computed vs `ground_truth.json` affected set
- [x] Critical-miss rate computed for hazmat / temp / oversized
- [x] Demo scenario critical-miss is **0** (or waiver documented)

## C. Options — CSRQ

- [x] Constraint compliance measured; **0** violations on demo (or CSRQ hard-fails as specified)
- [x] Slot feasibility measured against mock project44
- [x] NDCG@3 vs labeled preferred ranks (or documented partial labels)
- [x] Composite CSRQ produced; violation policy matches roadmap

## D. Recommendation — Faithfulness × Clarity

- [x] Gemini judge (Pro / configured `GEMINI_JUDGE_MODEL`) returns Faithfulness and Clarity in 0–1
- [x] Primary metric Faithfulness × Clarity reported
- [x] Judge prompt grounds claims in Impact/Options facts only

## E. Execution — SWE

- [x] Unauthorized write rate target **0** on harness checks
- [x] Approve path: field exactness + notification success scored
- [x] Reject path: PolicyHoldCredit = 1.0 when no writes

## F. Orchestrator — Pipeline Integrity + TTAR

- [x] Step order Impact → Options → Recommendation → HITL → Execution validated
- [x] Completion without unhandled exceptions scored/reported
- [x] TTAR (seconds to recommendation) reported beside EEDQ

## G. System — EEDQ

- [x] EEDQ uses roadmap weights (0.25 / 0.25 / 0.20 / 0.15 / 0.15)
- [x] Correct branch: SWE if approved else PolicyHoldCredit
- [x] Script prints per-agent metrics + EEDQ (+ TTAR) for the canned scenario

## H. Roadmap

- [x] Phase 4 items reflected as complete in `specs/roadmap.md` (checkboxes or clear section note)
- [x] Phase 5 items remain open

## Waivers / notes

- Judge model runtime id: `gemini-pro-latest` (`GEMINI_JUDGE_MODEL`) — role remains the Pro-tier judge per Techstack.
- Soft TTAR SLA: 120s (report + flag only; demo run ~10–13s).
- Latest run after validation fixes: Impact F1=1.0, CSRQ=1.000 (per-shipment NDCG@3=1.0), Faith×Clarity=1.0, SWE=1.0, PolicyHold=1.0, EEDQ=1.0 / 1.0, TTAR≈10.4s.
- Entry point: `python scripts/eval_phase4.py` → also writes `data/phase4_eval_last.json` (gitignored).
- **Bugs found in validation (fixed):**
  1. `score_reject` originally trusted the receipt only and would award PolicyHoldCredit=1 even if SAP fixtures were mutated out-of-band. Now requires unchanged SAP + notifications snapshots.
  2. Pipeline integrity was “non-empty fields” only. Now also checks package coherence (options per shipment, affected ⊆ impact, top option present).
  3. Approve notification score no longer treats receipt ids alone as success without a matching notification store entry.
- **Residual note (not a fail):** EEDQ(approved) reuses recommend-path scores from the first run and SWE from a second recommend+approve run. Scores can differ slightly if Gemini rankings change between calls; fixtures are reset between paths.

## Sign-off

| Field | Value |
|---|---|
| Feature | Phase 4 — Evaluation metrics |
| Branch | `feature/20260714-evaluation-metrics` |
| Date | 2026-07-15 |
| Result | **pass** |
| Reviewer | builder |
