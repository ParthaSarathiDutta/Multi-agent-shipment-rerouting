"""Shared JSON helpers for mock clients."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from config import get_settings


def data_dir() -> Path:
    return get_settings().data_path


def load_json(filename: str) -> Any:
    path = data_dir() / filename
    if not path.exists():
        raise FileNotFoundError(f"Fixture not found: {path}")
    with path.open(encoding="utf-8") as f:
        return json.load(f)


def save_json(filename: str, payload: Any) -> Path:
    path = data_dir() / filename
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, default=str)
        f.write("\n")
    return path
