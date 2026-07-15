"""Demo fixture reset — restore SAP shipments + clear project44 notifications."""

from __future__ import annotations

import json
from pathlib import Path

from mocks.json_store import data_dir, load_json, save_json

BASELINE_FILE = "sap_shipments.baseline.json"
SHIPMENTS_FILE = "sap_shipments.json"
NOTIFICATIONS_FILE = "project44_notifications.json"


def ensure_baseline() -> Path:
    """Copy current shipments to baseline if baseline is missing."""
    path = data_dir() / BASELINE_FILE
    if not path.exists():
        ships = load_json(SHIPMENTS_FILE)
        path.write_text(json.dumps(ships, indent=2, default=str) + "\n", encoding="utf-8")
    return path


def reset_demo_fixtures() -> dict[str, int]:
    """Restore SAP shipments from baseline and clear notifications."""
    ensure_baseline()
    baseline = load_json(BASELINE_FILE)
    save_json(SHIPMENTS_FILE, baseline)
    save_json(NOTIFICATIONS_FILE, [])
    return {"shipments_restored": len(baseline), "notifications_cleared": True}
