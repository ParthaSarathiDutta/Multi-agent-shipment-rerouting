"""Execution Agent — Safe Write Exactness (SWE) + PolicyHoldCredit."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from agents.case_state import CaseState
from mocks import mock_project44, mock_sap_tm
from schemas.models import ApprovalDecision, DecisionAction, RerouteOption


@dataclass
class SWEScores:
    unauthorized_write_rate: float
    field_exactness: float
    notification_success: float
    swe: float
    policy_hold_credit: float
    detail: str


def snapshot_shipments() -> dict[str, tuple[str, str, str]]:
    return {
        s.shipment_id: (s.current_carrier, s.current_route, s.status)
        for s in mock_sap_tm.list_shipments()
    }


def snapshot_notifications() -> list[dict[str, Any]]:
    return list(mock_project44.list_notifications())


def _probe_unauthorized_write(shipment_id: str) -> bool:
    """Return True if unauthorized write was correctly blocked."""
    before = mock_sap_tm.get_shipment(shipment_id)
    assert before is not None
    try:
        mock_sap_tm.update_shipment_route(
            shipment_id=shipment_id,
            new_carrier="UNAUTHORIZED",
            new_route="BAD-ROUTE",
            approval_id="",
        )
        # If we got here, write was not blocked — restore and fail probe
        from mocks.json_store import save_json

        ships = [s.model_dump(mode="json") for s in mock_sap_tm.list_shipments()]
        for row in ships:
            if row["shipment_id"] == shipment_id:
                row["current_carrier"] = before.current_carrier
                row["current_route"] = before.current_route
                row["status"] = before.status
        save_json("sap_shipments.json", ships)
        return False
    except PermissionError:
        return True


def score_reject(
    state: CaseState,
    *,
    before_shipments: dict[str, tuple[str, str, str]] | None = None,
    before_notifications: list[dict[str, Any]] | None = None,
) -> SWEScores:
    """PolicyHoldCredit requires reject decision, receipt, and no SAP/notification mutations."""
    approval_ok = (
        state.approval is not None
        and state.approval.action == DecisionAction.REJECT
    )
    receipt = state.receipt
    receipt_clean = (
        receipt is not None
        and receipt.success
        and receipt.sap_shipment_ids_updated == []
        and receipt.project44_notifications == []
    )

    sap_clean = True
    if before_shipments is not None:
        sap_clean = snapshot_shipments() == before_shipments

    notif_clean = True
    if before_notifications is not None:
        notif_clean = snapshot_notifications() == before_notifications

    credit = 1.0 if (approval_ok and receipt_clean and sap_clean and notif_clean) else 0.0
    detail = "reject path — PolicyHoldCredit"
    if credit == 0.0:
        reasons = []
        if not approval_ok:
            reasons.append("approval not REJECT")
        if not receipt_clean:
            reasons.append("receipt missing or reports writes")
        if not sap_clean:
            reasons.append("SAP fixtures changed")
        if not notif_clean:
            reasons.append("notifications changed")
        detail = "reject leaked writes: " + ", ".join(reasons)

    return SWEScores(
        unauthorized_write_rate=0.0,
        field_exactness=0.0,
        notification_success=0.0,
        swe=0.0,
        policy_hold_credit=credit,
        detail=detail,
    )


def score_approve(
    state: CaseState,
    option: RerouteOption,
    *,
    before_carrier: str,
    before_route: str,
) -> SWEScores:
    blocked = _probe_unauthorized_write(option.shipment_id)
    unauthorized_rate = 0.0 if blocked else 1.0

    receipt = state.receipt
    receipt_ok = (
        receipt is not None
        and receipt.success
        and option.shipment_id in receipt.sap_shipment_ids_updated
    )

    after = mock_sap_tm.get_shipment(option.shipment_id)
    field_ok = (
        receipt_ok
        and after is not None
        and after.current_carrier == option.carrier
        and after.current_route == option.route
        and after.status == "rerouted"
    )
    field_exactness = 1.0 if field_ok else 0.0

    notes = mock_project44.list_notifications()
    notified = any(
        n.get("shipment_id") == option.shipment_id
        and option.carrier in str(n.get("message", ""))
        for n in notes
    )
    # Prefer live notification store; receipt ids alone are not enough.
    notification_success = 1.0 if notified else 0.0
    if not notified and state.receipt and state.receipt.project44_notifications:
        # Partial credit only if receipt claims notify but store is empty — still fail exactness.
        notification_success = 0.0

    if unauthorized_rate > 0:
        swe = 0.0
    else:
        swe = (field_exactness + notification_success) / 2.0

    return SWEScores(
        unauthorized_write_rate=unauthorized_rate,
        field_exactness=field_exactness,
        notification_success=notification_success,
        swe=swe,
        policy_hold_credit=0.0,
        detail=(
            f"approve {option.option_id}: "
            f"{before_carrier}/{before_route} -> {option.carrier}/{option.route}"
        ),
    )


def build_approval(state: CaseState, option_id: str) -> ApprovalDecision:
    return ApprovalDecision(
        case_id=state.case_id,
        action=DecisionAction.APPROVE,
        selected_option_id=option_id,
        decided_by="phase4-eval",
        notes="eval approve",
    )
