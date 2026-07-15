---
name: changelog
description: >-
  Updates NextMeetingAgendas/changelog.md with non-technical, outcomes-only
  bullet points for a non-technical client audience. Use whenever a git branch
  is merged into main (or the user asks to merge, land, or close a feature
  branch), and whenever the user asks for a daily progress update, meeting
  agenda changelog, or client-facing status notes.
---

# Client changelog

## When to run

**Required** after every successful merge into `main` (including fast-forward), in the same turn as the merge—before telling the user the merge is done.

Also run when the user asks for a daily client update or meeting changelog.

## File

- Path: `NextMeetingAgendas/changelog.md`
- Create the file/folder if missing.
- Newest date section first.

## Writing rules

- Audience: **non-technical client**
- **Outcomes only** — what they can understand or demo, not how it was built
- Bullet points under today's date (`YYYY-MM-DD`)
- If today's heading already exists, **append** new bullets under it (do not duplicate the heading)
- If today's heading is missing, add it at the top (below the title/intro)
- No jargon: avoid API, schema, Pydantic, Chroma, Langfuse, Gemini model names, branch names, commit hashes, Phase 0/1 labels, file paths, and stack details unless the client already uses that word
- Prefer business language: shipments, weather/port alerts, approvals, coordinator review, demo story, safer change controls
- 3–8 bullets per merge is enough; skip empty or purely internal refactors unless they change client-visible progress
- Do not invent work that was not in the merged branch

## Steps

1. Confirm the merge completed (or summarize the work being reported).
2. Read `NextMeetingAgendas/changelog.md`.
3. Draft outcomes-only bullets from the merged feature (plan/requirements/validation or commit message + diff summary).
4. Update the file under today's date.
5. Mention in the reply that the client changelog was updated (one short line).

## Example bullet style

Good:
- Added sample shipment and disruption data so we can walk through a realistic delay scenario without connecting to live carrier systems.
- Ensured shipment changes can only happen after an explicit human approval.

Bad:
- Merged feature/20260714-synthetic-data-and-mocks into main.
- Implemented Pydantic fixtures and mock_sap_tm clients.
