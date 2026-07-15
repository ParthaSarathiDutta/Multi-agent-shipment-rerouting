#!/usr/bin/env python3
"""Phase 2 end-to-end smoke: recommend → approve → execute."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from agents.orchestrator import execute_approved, reject_case, run_until_recommendation
from config import get_settings
from mocks import mock_sap_tm
from mocks.scenario import load_ground_truth
from schemas.models import ApprovalDecision, DecisionAction
from services.langfuse_client import langfuse_status


def main() -> None:
    settings = get_settings()
    assert settings.gemini_api_key, "GEMINI_API_KEY required"
    ok, err = langfuse_status()
    if ok:
        print("Langfuse: authenticated")
    else:
        print(f"Langfuse: FALLBACK local spans ({err})")

    truth = load_ground_truth()
    state = run_until_recommendation(truth.case_id)
    assert state.package is not None

    predicted = set(state.shipment_ids)
    expected = set(truth.affected_shipment_ids)
    overlap = predicted & expected
    print(f"Impact predicted={sorted(predicted)}")
    print(f"Ground truth={sorted(expected)}")
    print(f"Overlap={sorted(overlap)} recall={len(overlap)/len(expected):.2f}")
    assert "SHP-001" in predicted, "hazmat SHP-001 must be affected"
    assert len(overlap) >= 3, "Impact should recover most ground-truth shipments"

    # Reject path — confirm no writes across all shipments
    before_all = {
        s.shipment_id: (s.current_carrier, s.current_route, s.status)
        for s in mock_sap_tm.list_shipments()
    }
    rejected = reject_case(state, notes="smoke reject")
    assert rejected.receipt is not None
    assert rejected.receipt.sap_shipment_ids_updated == []
    for s in mock_sap_tm.list_shipments():
        assert (s.current_carrier, s.current_route, s.status) == before_all[s.shipment_id]
    print("PASS reject path (no writes)")

    top_id = state.package.top_option_id
    assert state.package is not None
    top = next(o for o in state.all_options() if o.option_id == top_id)
    before = mock_sap_tm.get_shipment(top.shipment_id)
    assert before is not None
    print("Package:", state.package.headline)
    print("Top option:", top.option_id, top.carrier, top.route)

    approval = ApprovalDecision(
        case_id=state.case_id,
        action=DecisionAction.APPROVE,
        selected_option_id=top.option_id,
        decided_by="smoke",
    )
    state = execute_approved(state, approval)
    assert state.receipt and state.receipt.success
    after = mock_sap_tm.get_shipment(top.shipment_id)
    assert after and after.current_carrier == top.carrier
    assert after.status == "rerouted"
    print("PASS approve path", state.receipt.detail)

    # Restore only the shipment we changed, using its pre-approve snapshot
    from mocks.json_store import save_json

    ships = [s.model_dump(mode="json") for s in mock_sap_tm.list_shipments()]
    for s in ships:
        if s["shipment_id"] == top.shipment_id:
            s["current_carrier"] = before.current_carrier
            s["current_route"] = before.current_route
            s["status"] = before.status
    save_json("sap_shipments.json", ships)
    save_json("project44_notifications.json", [])
    print("Phase 2 smoke OK")


if __name__ == "__main__":
    main()
