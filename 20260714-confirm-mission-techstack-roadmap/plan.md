# Plan: Confirm mission, tech stack, and roadmap

Feature folder: `20260714-confirm-mission-techstack-roadmap`  
Roadmap item: Phase 0 — Confirm mission, tech stack, and roadmap (`specs/`)  
Branch: `feature/20260714-confirm-mission-techstack-roadmap`

## Goal

Treat the existing `specs/` documents as the locked baseline for the demo: review them for completeness and consistency with the case study and suggested architecture, fix any gaps found during review, and mark the Phase 0 confirmation item done.

## Current state

Already present:

- [specs/Mission.md](../specs/Mission.md)
- [specs/Techstack.md](../specs/Techstack.md)
- [specs/roadmap.md](../specs/roadmap.md)
- [suggested_architecture.md](../suggested_architecture.md)
- [ProblemStatement.docx](../ProblemStatement.docx)

This feature is a **sign-off / hardening** pass, not a greenfield write of the three specs.

## Steps

1. **Read and align**
   - Re-read Problem Statement, Mission, Techstack, Roadmap, and Suggested Architecture.
   - List mismatches (e.g. CLI-only vs UI-first, model names, agent list, eval metrics).

2. **Resolve gaps in specs only**
   - Update `specs/*.md` where confirmation reveals missing decisions or contradictions.
   - Do **not** scaffold `data/`, agents, or UI in this feature (those are later Phase 0 / Phase 1 items).

3. **Confirmation checklist**
   - Walk [validation.md](validation.md) and record pass/fail.
   - Check off Phase 0 item “Confirm mission, tech stack, and roadmap” in `specs/roadmap.md` when validation passes.

4. **Hand-off**
   - Note any open questions that belong to later features (scaffold, synthetic data, UI).
   - Merge-ready when validation.md is all green (or accepted waivers documented).

## Out of scope

- Repo folder scaffolding (`data/`, `mocks/`, `agents/`, `ui/`, `evals/`)
- Gemini / Langfuse / ChromaDB wiring
- Pydantic schema implementation
- Synthetic data generation
- Agent or UI code

## Done when

[validation.md](validation.md) criteria pass and the roadmap confirmation checkbox is marked complete.
