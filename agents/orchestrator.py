"""Orchestrator — sequences agents and enforces HITL before writes."""

from __future__ import annotations

from schemas.models import ApprovalDecision, DecisionAction
from services.langfuse_client import flush, observe

from agents.case_state import CaseState
from agents import execution, impact, options, recommendation

DEFAULT_CASE_ID = "CASE-GULF-HOU-001"


def run_until_recommendation(case_id: str = DEFAULT_CASE_ID) -> CaseState:
    """Impact → Options → Recommendation. Does not write SAP/project44."""
    with observe("orchestrator_recommend", metadata={"case_id": case_id}):
        state = CaseState(case_id=case_id)
        state = impact.find_affected_shipments(state)
        state = options.rank_options(state)
        state = recommendation.build_package(state)
        flush()
        return state


def execute_approved(state: CaseState, approval: ApprovalDecision) -> CaseState:
    """Run Execution Agent after a validated approval decision."""
    with observe("orchestrator_execute", metadata={"case_id": state.case_id}):
        state = execution.execute(state, approval)
        flush()
        return state


def reject_case(state: CaseState, *, decided_by: str = "coordinator", notes: str = "") -> CaseState:
    approval = ApprovalDecision(
        case_id=state.case_id,
        action=DecisionAction.REJECT,
        decided_by=decided_by,
        notes=notes,
    )
    return execute_approved(state, approval)


def run_case(case_id: str = DEFAULT_CASE_ID) -> dict:
    """Backward-compatible status helper used by demo.py."""
    state = run_until_recommendation(case_id)
    assert state.package is not None
    return {
        "case_id": state.case_id,
        "status": "awaiting_approval",
        "affected_shipment_ids": state.shipment_ids,
        "top_option_id": state.package.top_option_id,
        "headline": state.package.headline,
    }
