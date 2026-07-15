#!/usr/bin/env python3
"""Append one user prompt to NextMeetingAgendas/prompts.md."""

from __future__ import annotations

import re
import sys
from datetime import datetime
from pathlib import Path


def repo_root() -> Path:
    here = Path(__file__).resolve().parent
    for parent in [here, *here.parents]:
        if (parent / "NextMeetingAgendas").is_dir() or (parent / ".git").exists():
            return parent
    return here.parent


PROMPTS_FILE = repo_root() / "NextMeetingAgendas" / "prompts.md"
HEADER = "# User prompts\n\nCollected from this project conversation session.\n\n"
SKIP_SNIPPETS = (
    "Briefly inform the user about the task result",
    "<mcp_meta_tools>",
)


def next_index(content: str) -> int:
    nums = [int(n) for n in re.findall(r"^## (\d+)\.", content, re.MULTILINE)]
    return max(nums, default=0) + 1


def format_timestamp(dt: datetime) -> str:
    local = dt.astimezone()
    weekday = local.strftime("%A")
    month_day_year = local.strftime("%b %d, %Y").replace(" 0", " ")
    hour = local.strftime("%I").lstrip("0") or "12"
    minute = local.strftime("%M")
    ampm = local.strftime("%p")
    offset = local.utcoffset()
    if offset is None:
        tz_label = "local"
    else:
        total_min = int(offset.total_seconds() // 60)
        sign = "+" if total_min >= 0 else "-"
        total_min = abs(total_min)
        tz_label = f"UTC{sign}{total_min // 60}"
        if total_min % 60:
            tz_label += f":{total_min % 60:02d}"
    return f"{weekday}, {month_day_year}, {hour}:{minute} {ampm} ({tz_label})"


def blockquote(text: str) -> str:
    lines = text.splitlines() or [""]
    return "\n".join(f"> {line}" if line else ">" for line in lines)


def last_entry_text(content: str) -> str:
    matches = list(re.finditer(r"^## \d+\..*?\n\n((?:>.*\n?)+)", content, re.MULTILINE))
    if not matches:
        return ""
    block = matches[-1].group(1)
    return "\n".join(line.removeprefix("> ").strip() for line in block.splitlines()).strip()


def normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def should_skip(text: str) -> bool:
    if not text.strip():
        return True
    return any(snippet in text for snippet in SKIP_SNIPPETS)


def append_prompt(text: str) -> int | None:
    text = text.strip()
    if should_skip(text):
        return None

    PROMPTS_FILE.parent.mkdir(parents=True, exist_ok=True)
    content = PROMPTS_FILE.read_text(encoding="utf-8") if PROMPTS_FILE.exists() else HEADER
    if not content.startswith("# User prompts"):
        content = HEADER + content

    if normalize(text) == normalize(last_entry_text(content)):
        return None

    idx = next_index(content)
    ts = format_timestamp(datetime.now().astimezone())
    entry = f"## {idx}. {ts}\n\n{blockquote(text)}\n\n"
    PROMPTS_FILE.write_text(content.rstrip() + "\n\n" + entry, encoding="utf-8")
    return idx


def main() -> None:
    text = sys.stdin.read() if not sys.stdin.isatty() else " ".join(sys.argv[1:])
    result = append_prompt(text)
    if result is None:
        sys.exit(0)
    print(f"Appended prompt #{result} to {PROMPTS_FILE}")


if __name__ == "__main__":
    main()
