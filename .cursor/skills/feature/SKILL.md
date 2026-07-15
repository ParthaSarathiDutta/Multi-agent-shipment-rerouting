---
name: feature
description: >-
  Starts the next roadmap feature: reads specs/roadmap.md, creates a dated
  feature folder with plan.md / requirements.md / validation.md, and opens a
  git branch. Use when the user asks to start the next feature, begin a phase,
  scaffold a feature, or repeats the feature-kickoff workflow (roadmap → folder
  → plan/requirements/validation → branch).
---

# Feature kickoff

Turn the next incomplete roadmap phase into a branch + feature-spec folder. **Do not implement code** unless the user explicitly asks after the specs exist.

## When to run

User asks to start/build the next feature, work the next roadmap item/phase, or describes this workflow (roadmap → `YYYYMMDD-name` folder → plan/requirements/validation → branch).

## Inputs to read first

1. [`specs/roadmap.md`](../../specs/roadmap.md) — find the next feature
2. [`specs/Mission.md`](../../specs/Mission.md) — goals / non-goals
3. [`specs/Techstack.md`](../../specs/Techstack.md) — locked stack
4. Prior feature folders at repo root (`YYYYMMDD-*`) for tone/structure

## What “next feature” means

- **Default:** the next **whole phase** whose checklist is not fully done (e.g. “Phase 2 — Multi-agent backend”), not a single checkbox.
- Name the folder from the **phase title**, kebab-case (e.g. `20260714-multi-agent-backend`).
- If the user clearly asks for one checkbox only, follow that instead.
- If several phases are open or scope is ambiguous, **ask before creating files**.

## Steps

1. Confirm clean git state on `main` (or ask before branching from another branch).
2. Identify the next feature from `specs/roadmap.md`.
3. Ask any blocking questions (API keys, optional items, scope cuts). Prefer 1–2 critical questions.
4. Create and check out branch: `feature/YYYYMMDD-<kebab-feature-name>` (today’s date).
5. Create root folder: `YYYYMMDD-<kebab-feature-name>/` with exactly:
   - `plan.md` — how to execute the feature
   - `requirements.md` — scope, decisions, context
   - `validation.md` — pass/fail checklist for “feature succeeded”
6. Align plan/requirements with Mission + Techstack (HITL, mocks vs live APIs, model roles, UI priority).
7. Stop after the specs (and optional commit of the feature spec if the user asks). Wait for “implement” before coding.

## File expectations

### plan.md
- Goal, roadmap checklist covered, step-by-step build order, out of scope, done-when pointing at validation.md

### requirements.md
- Context (phase + mission), scope in/out, decisions table, open questions, acceptance intent

### validation.md
- Checkbox sections matching the plan
- Waivers area + sign-off table (branch, date, result pending)

## Naming

| Item | Pattern | Example |
|---|---|---|
| Folder | `YYYYMMDD-kebab-name` | `20260714-multi-agent-backend` |
| Branch | `feature/YYYYMMDD-kebab-name` | `feature/20260714-multi-agent-backend` |

Use today’s date. Keep names short and phase-based.

## Ask before assuming

- Optional roadmap items (e.g. Chroma) — include now or waive?
- Missing credentials (e.g. Gemini) — curated fallback OK?
- UI vs backend sequencing if the phase could split?

## After kickoff (not this skill unless asked)

Typical follow-ons the user may request separately:

1. Commit the feature spec
2. Implement per plan/requirements/validation
3. Validate
4. Commit → merge to `main` → delete branch → update client changelog (see `changelog` skill)

## Anti-patterns

- Do not start implementation during kickoff
- Do not name the folder after only the first checkbox when the user wants the whole phase
- Do not skip Mission/Techstack alignment
- Do not invent live vendor APIs when Techstack says synthetic/mocks
