# Validation: Specs and scaffolding (Phase 0)

Mark each item `[x]` when verified. Phase 0 succeeds only if **all sections** pass (or waivers are recorded).

## A. Specs confirmation

- [ ] `specs/Mission.md` exists and states mission, success criteria, non-goals
- [ ] `specs/Techstack.md` lists Gemini models, ChromaDB, Langfuse, Pydantic, UI-first, mocks
- [ ] `specs/roadmap.md` includes Phase 0–5 and EEDQ / per-agent metrics
- [ ] Specs are consistent with each other and with HITL-before-write
- [ ] No primary “CLI-only” UX contradicting UI-first Techstack
- [ ] UI framework choice recorded (default Streamlit) or explicitly deferred with owner note

## B. Repo scaffolding

- [ ] `data/` exists (tracked, even if empty via `.gitkeep`)
- [ ] `mocks/` exists as a Python package (or clearly stubbed)
- [ ] `agents/` exists as a Python package (or clearly stubbed)
- [ ] `ui/` exists as a package / app placeholder
- [ ] `evals/` exists as a package / placeholder
- [ ] Demo entrypoint exists (`demo.py` and/or `demo/`)
- [ ] Minimal `README.md` explains install + env setup
- [ ] `requirements.txt` or equivalent lists at least: pydantic, python-dotenv, and placeholders/notes for google-genai, chromadb, langfuse, streamlit

## C. Environment config

- [ ] `.env.example` documents Gemini, Langfuse, and Chroma paths/keys
- [ ] Real `.env` is gitignored and not committed
- [ ] Config module loads settings (missing optional keys fail loudly or degrade safely — documented)
- [ ] Default model names in example match Techstack naming

## D. Shared Pydantic schemas

- [ ] Schema module importable (e.g. `from schemas... import ...`)
- [ ] Models exist for: disruption/signal event, shipment, reroute option, recommendation package, approval payload
- [ ] Invalid sample payloads raise validation errors (smoke-checked)
- [ ] Schemas have no dependency on live external APIs

## E. Phase 0 roadmap closure

- [ ] Roadmap item: Confirm mission, tech stack, and roadmap — checked
- [ ] Roadmap item: Scaffold repo — checked
- [ ] Roadmap item: Wire env config — checked
- [ ] Roadmap item: Add shared Pydantic schemas — checked
- [ ] No Phase 1+ items incorrectly marked done

## Waivers / notes

_None yet._

## Sign-off

| Field | Value |
|---|---|
| Feature | Phase 0 — Specs and scaffolding |
| Branch | `feature/20260714-specs-and-scaffolding` |
| Date | 2026-07-14 |
| Result | _Pending_ (pass / pass-with-waivers / fail) |
| Reviewer | |
