#!/usr/bin/env python3
"""Demo entrypoint — runs Phase 2 recommend path for the canned case."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from agents.orchestrator import run_case
from config import get_settings
from services.langfuse_client import langfuse_status


def main() -> None:
    settings = get_settings()
    print("Disruption Response Demo — canned case CLI")
    print(f"  data_dir     : {settings.data_path}")
    print(f"  chroma_path  : {settings.chroma_persist_path}")
    print(f"  llm_model    : {settings.gemini_llm_model}")
    print(f"  embed_model  : {settings.gemini_embedding_model}")
    print(f"  gemini_key   : {'set' if settings.gemini_api_key else 'MISSING'}")
    ok, err = langfuse_status()
    print(f"  langfuse     : {'ok' if ok else f'fallback ({err})'}")
    print()
    result = run_case("CASE-GULF-HOU-001")
    print(result)
    print()
    print("Live demo:     ./scripts/run_demo.sh --ui")
    print("Scores:        ./scripts/run_demo.sh --scores")
    print("Talk track:    docs/demo_talk_track.md")
    print("Langfuse:      docs/demo_langfuse.md")


if __name__ == "__main__":
    main()
