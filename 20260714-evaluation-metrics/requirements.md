# Requirements: Evaluation metrics (Phase 4)

## Context

Next roadmap phase after Phase 3 ([specs/roadmap.md](../specs/roadmap.md)):

> Phase 4 — Evaluation metrics (per agent + system)

Delivers Mission.md success criterion: *every agent and the full pipeline have measurable evaluation metrics*. Judge / review model is **Gemini 3.1 Pro** per [specs/Techstack.md](../specs/Techstack.md). Ground truth comes from labeled synthetic fixtures (`data/ground_truth.json`), not live systems.

MVP clarification note: walkthrough MVP is already demo-ready; this phase adds the **prove quality with scores** layer.

## Scope (in)

1. Per-agent metrics: Impact F1 (+ critical-miss), Options CSRQ, Recommendation Faithfulness × Clarity, Execution SWE, Orchestrator Pipeline Integrity
2. System EEDQ with roadmap weights + PolicyHoldCredit on safe reject
3. Companion TTAR (time to actionable recommendation)
4. Runnable script that prints scores for `CASE-GULF-HOU-001`
5. Replace `evals/` stubs with real implementations

## Scope (out)

- Phase 5 demo packaging / talk track (except printing scores that Phase 5 will later cite)
- Building a full scores UI in Streamlit (unless a tiny optional display is trivial)
- Evaluating live vendor integrations
- Multi-case regression suite as a requirement (canned case is mandatory; more cases optional)

## Decisions

| Topic | Decision |
|---|---|
| Feature unit | Entire Phase 4 |
| Folder / branch | `20260714-evaluation-metrics` / `feature/20260714-evaluation-metrics` |
| Primary case | `CASE-GULF-HOU-001` + `ground_truth.json` |
| Judge model | Gemini 3.1 Pro via `GEMINI_JUDGE_MODEL` (override if API id differs) |
| Data plane | Existing mocks/fixtures only |
| HITL paths | Eval harness must exercise **approve** and **reject** for SWE / PolicyHoldCredit |
| Fixture safety | Restore baseline after write tests |
| Langfuse scores | Nice-to-have attach; not a Phase 4 blocker |
| UI | CLI report required; Streamlit score panel optional stretch |

## Locked tech (must honor)

- Synthetic / mock posture
- Pydantic for structured judge outputs where useful
- Gemini 3.1 Pro as LLM-as-judge (not Flash for faithfulness/clarity)
- Human approval semantics reflected in PolicyHoldCredit / SWE
- No live SAP / project44 / weather APIs

## Setup required before implement

1. `.env` with `GEMINI_API_KEY`; confirm judge model id works (smoke one Pro call)
2. Phase 2 smoke still green; demo reset baseline present
3. `pip install -r requirements.txt`

## Open questions

1. **Judge model id:** if `gemini-3.1-pro` 404s, allow documented override (same pattern as Flash → `gemini-flash-latest`) without changing the *role* (still the judge tier).
2. **NDCG oracle:** use `preferred_option_ranks` in ground truth; if incomplete for some shipments, document waiver and score only labeled ones.
3. **Soft TTAR SLA:** propose a demo-friendly threshold (e.g. report value always; fail only if extreme outlier) — finalize during implement notes.

## Acceptance intent

A developer can run one eval command on the Gulf/Houston case and see per-agent quality plus a single EEDQ number (and TTAR) that matches the roadmap definitions — enough to tell a client *how good* the decision package was, not only that the walkthrough ran.
