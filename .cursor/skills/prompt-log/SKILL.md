---
name: prompt-log
description: >-
  MANDATORY first action every turn: append the user's message to
  NextMeetingAgendas/prompts.md (weekday date, time, blockquote) via
  scripts/append_prompt.py. Use at the start of EVERY user turn in this
  project—any prompt, question, instruction, yes/no answer, UI feedback, or
  screenshot-only message—before other skills or implementation. Also use when
  the user asks to log, record, update, or fix prompts.md.
---

# Prompt log

Keep a running archive of user prompts for meeting prep and retrospectives.

## Priority

This skill is **mandatory and first**. Do not wait for the user to say “log this.”
If other skills also apply (feature, changelog), **log the prompt first**, then continue.

## When to run

**Required at the start of every user turn** in this project, before other work:

- Questions, instructions, feature requests, commits, UI feedback, etc.
- Screenshot-only messages → log as `[Shared screenshot — no text prompt]`
- Short answers (`1a, 2 root`, `yes`, etc.) → still log

**Skip logging** only when:

- The message is empty
- The message is a system/meta injection (e.g. “Briefly inform the user about the task result…”)
- The message is identical to the **last** entry already in `prompts.md` (duplicate rerun)

Do **not** skip logging because the user also attached an image — strip image markup and log the text (or the screenshot placeholder).

## File

- Path: `NextMeetingAgendas/prompts.md`
- Create the file/folder if missing
- **Append only** — never rewrite or renumber existing entries unless the user explicitly asks for a full rebuild/export

## Entry format

Match the existing archive style:

```markdown
## 42. Wednesday, Jul 15, 2026, 12:53 AM (UTC-5)

> The user's prompt text here.
> Second line stays blockquoted.
```

Rules:

1. Heading: `## {next_number}. {Weekday}, {Mon} {DD}, {YYYY}, {H:MM} {AM|PM} ({UTC±offset})`
2. Blank line, then the prompt as blockquotes (`> ` prefix per line)
3. Blank line after the entry
4. Number = last `## N.` in the file + 1

## Preferred method: script

Run from repo root as the **first tool call** of the turn (stdin avoids shell-escaping issues):

```bash
printf '%s' 'USER_PROMPT_TEXT' | python scripts/append_prompt.py
```

Or:

```bash
python scripts/append_prompt.py "USER_PROMPT_TEXT"
```

The script handles numbering, timestamps, duplicates, and file creation.

## Manual fallback

If the script cannot run:

1. Read `NextMeetingAgendas/prompts.md`
2. Determine the next index
3. Append one entry in the format above using the current local date/time
4. Do not paraphrase the user's words

## After logging

- Continue with the user's actual request normally
- Do **not** mention the log update unless the user asked to update `prompts.md` or the append failed

## Bulk backfill

When the user says logging was missed, or asks to export/rebuild history:

- Append any missing prompts from this conversation (do not renumber older entries)
- Exclude system/meta injections
- Deduplicate consecutive identical prompts
- Keep the same `## N. timestamp` + blockquote format

## Anti-patterns

- Do not log assistant text
- Do not log tool results
- Do not renumber existing entries on routine turns
- Do not skip logging on “small” user messages unless they are exact duplicates of the last entry
- Do not rely on “remembering” to log later—do it in the first tool batch
