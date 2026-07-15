#!/usr/bin/env python3
"""Demo entrypoint — Phase 0 scaffold only."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from agents.orchestrator import run_case
from config import get_settings


def main() -> None:
    settings = get_settings()
    print("Disruption Response Demo — Phase 0 scaffold")
    print(f"  data_dir     : {settings.data_path}")
    print(f"  chroma_path  : {settings.chroma_persist_path}")
    print(f"  llm_model    : {settings.gemini_llm_model}")
    print(f"  judge_model  : {settings.gemini_judge_model}")
    print(f"  data_model   : {settings.gemini_data_model}")
    print(f"  embed_model  : {settings.gemini_embedding_model}")
    print(f"  langfuse_on  : {settings.langfuse_enabled}")
    print(f"  gemini_key   : {'set' if settings.gemini_api_key else 'missing (ok for Phase 0)'}")
    print()
    print(run_case("phase0-scaffold"))
    print()
    print("Next: Phase 2 multi-agent backend. UI: streamlit run ui/app.py")
    print("Phase 1 fixtures: python scripts/smoke_phase1.py")


if __name__ == "__main__":
    main()
