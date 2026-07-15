#!/usr/bin/env python3
"""Phase 3 smoke: UI helpers + HITL paths + demo fixture reset."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from agents.orchestrator import DEFAULT_CASE_ID, execute_approved, reject_case, run_until_recommendation
from config import get_settings
from mocks import mock_sap_tm
from mocks.demo_reset import ensure_baseline, reset_demo_fixtures
from schemas.models import ApprovalDecision, DecisionAction
from ui.helpers import langfuse_optional_link, option_choice_label, snapshot_shipment


def main() -> None:
    settings = get_settings()
    assert settings.gemini_api_key, "GEMINI_API_KEY required"

    ensure_baseline()
    reset_demo_fixtures()
    print("PASS fixture reset")

    host, hint = langfuse_optional_link()
    assert "http" in host or "localhost" in host
    assert "langfuse" in hint.lower() or "http" in hint
    print("PASS langfuse hint", host)

    state = run_until_recommendation(DEFAULT_CASE_ID)
    assert state.package is not None
    top = next(o for o in state.package.options if o.option_id == state.package.top_option_id)
    ship = next(s for s in state.shipments if s.shipment_id == top.shipment_id)
    assert option_choice_label(top, ship, recommended=True)
    print("PASS recommend + plain labels", state.package.headline)

    before_all = {
        s.shipment_id: (s.current_carrier, s.current_route, s.status)
        for s in mock_sap_tm.list_shipments()
    }
    rejected = reject_case(state, notes="phase3 smoke reject")
    assert rejected.receipt and rejected.receipt.sap_shipment_ids_updated == []
    for s in mock_sap_tm.list_shipments():
        assert (s.current_carrier, s.current_route, s.status) == before_all[s.shipment_id]
    print("PASS reject (UI path)")

    reset_demo_fixtures()
    state = run_until_recommendation(DEFAULT_CASE_ID)
    assert state.package is not None
    top = next(o for o in state.all_options() if o.option_id == state.package.top_option_id)
    before = mock_sap_tm.get_shipment(top.shipment_id)
    assert before is not None
    before_snap = snapshot_shipment(before)

    state = execute_approved(
        state,
        ApprovalDecision(
            case_id=state.case_id,
            action=DecisionAction.APPROVE,
            selected_option_id=top.option_id,
            decided_by="phase3-smoke",
        ),
    )
    after = mock_sap_tm.get_shipment(top.shipment_id)
    assert after and after.current_carrier == top.carrier
    after_snap = snapshot_shipment(after)
    assert before_snap["current_route"] != after_snap["current_route"] or before_snap[
        "current_carrier"
    ] != after_snap["current_carrier"] or before_snap["status"] != after_snap["status"]
    print("PASS approve before/after", before_snap, "→", after_snap)

    reset_demo_fixtures()
    restored = mock_sap_tm.get_shipment(top.shipment_id)
    assert restored is not None
    assert restored.current_carrier == before.current_carrier
    assert restored.current_route == before.current_route
    assert restored.status == before.status
    print("PASS restore after approve")

    # Import Streamlit app module (does not start server)
    import ui.app as app_mod  # noqa: F401

    print("Phase 3 smoke OK")


if __name__ == "__main__":
    main()
