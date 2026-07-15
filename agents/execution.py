"""Execution Agent — HITL-gated mock SAP / project44 writes."""

from __future__ import annotations

from datetime import datetime, timezone
from uuid import uuid4

from mocks import mock_project44, mock_sap_tm
from mocks.json_store import load_json, save_json
from schemas.models import ApprovalDecision, DecisionAction, ExecutionReceipt
from services.langfuse_client import observe

from agents.case_state import CaseState


def _append_audit(entry: dict) -> None:
    try:
        existing = load_json("audit_log.json")
        if not isinstance(existing, list):
            existing = []
    except FileNotFoundError:
        existing = []
    existing.append(entry)
    save_json("audit_log.json", existing)


def execute(state: CaseState, approval: ApprovalDecision) -> CaseState:
    with observe("execution_agent", metadata={"case_id": state.case_id}) as span:
        if approval.case_id != state.case_id:
            raise ValueError("approval.case_id does not match case")
        if approval.action == DecisionAction.APPROVE and not approval.selected_option_id:
            raise ValueError("selected_option_id required for APPROVE")

        if approval.action == DecisionAction.REJECT:
            state.approval = approval
            receipt = ExecutionReceipt(
                receipt_id=f"RCPT-{uuid4().hex[:8]}",
                case_id=state.case_id,
                approval=approval,
                sap_shipment_ids_updated=[],
                project44_notifications=[],
                executed_at=datetime.now(tz=timezone.utc),
                success=True,
                detail="Rejected — no writes performed",
            )
            state.receipt = receipt
            _append_audit(receipt.model_dump(mode="json"))
            span.update(output={"action": "reject", "writes": 0})
            return state

        if not state.package:
            raise RuntimeError("Cannot execute without recommendation package")
        option_id = approval.selected_option_id
        option = next((o for o in state.package.options if o.option_id == option_id), None)
        if option is None:
            # also search all ranked options
            option = next((o for o in state.all_options() if o.option_id == option_id), None)
        if option is None:
            raise ValueError(f"Unknown option_id: {option_id}")

        approval_token = f"{approval.case_id}:{option.option_id}:{approval.decided_by}"
        updated = mock_sap_tm.update_shipment_route(
            shipment_id=option.shipment_id,
            new_carrier=option.carrier,
            new_route=option.route,
            approval_id=approval_token,
        )
        note = mock_project44.send_notification(
            shipment_id=option.shipment_id,
            carrier=option.carrier,
            message=(
                f"Reroute approved for {option.shipment_id}: "
                f"{option.carrier} via {option.route}"
            ),
            approval_id=approval_token,
            case_id=state.case_id,
        )

        state.approval = approval
        receipt = ExecutionReceipt(
            receipt_id=f"RCPT-{uuid4().hex[:8]}",
            case_id=state.case_id,
            approval=approval,
            sap_shipment_ids_updated=[updated.shipment_id],
            project44_notifications=[note["notification_id"]],
            executed_at=datetime.now(tz=timezone.utc),
            success=True,
            detail=(
                f"Updated {updated.shipment_id} to {updated.current_carrier} "
                f"/ {updated.current_route}"
            ),
        )
        state.receipt = receipt
        _append_audit(receipt.model_dump(mode="json"))
        span.update(
            output={
                "action": "approve",
                "shipment_id": updated.shipment_id,
                "carrier": updated.current_carrier,
                "notification_id": note["notification_id"],
            }
        )
        return state
