"""Phase 4 eval harness for the canned Gulf/Houston case."""

from __future__ import annotations

import time
from dataclasses import asdict, dataclass
from typing import Any

from agents.orchestrator import DEFAULT_CASE_ID, execute_approved, reject_case, run_until_recommendation
from evals.eedq import EEDQResult, compute_eedq
from evals.execution_swe import (
    build_approval,
    score_approve,
    score_reject,
    snapshot_notifications,
    snapshot_shipments,
)
from evals.impact import ImpactScores, shipment_impact_f1
from evals.options_csrq import CSRQScores, compute_csrq
from evals.pipeline import PipelineScores, score_pipeline
from evals.recommendation_judge import RecommendationScores, score_recommendation
from mocks import mock_sap_tm
from mocks.demo_reset import ensure_baseline, reset_demo_fixtures
from mocks.scenario import load_ground_truth


@dataclass
class Phase4Report:
    case_id: str
    impact: ImpactScores
    csrq: CSRQScores
    recommendation: RecommendationScores
    pipeline: PipelineScores
    swe_approve: Any
    policy_hold: Any
    eedq_approved: EEDQResult
    eedq_hold: EEDQResult
    ttar_seconds: float


def run_phase4_eval(case_id: str = DEFAULT_CASE_ID) -> Phase4Report:
    ensure_baseline()
    reset_demo_fixtures()
    truth = load_ground_truth()
    assert truth.case_id == case_id

    t0 = time.perf_counter()
    completed = True
    try:
        state = run_until_recommendation(case_id)
    except Exception:
        completed = False
        raise
    ttar = time.perf_counter() - t0

    all_by_id = {s.shipment_id: s for s in mock_sap_tm.list_shipments()}
    impact = shipment_impact_f1(
        state.shipments,
        truth.affected_shipment_ids,
        all_shipments_by_id=all_by_id,
    )
    csrq = compute_csrq(state.shipments, state.options_by_shipment, truth.preferred_option_ranks)
    recommendation = score_recommendation(state)
    pipeline = score_pipeline(state, ttar_seconds=ttar, completed=completed)

    # Reject path → PolicyHoldCredit (verify fixtures, not only receipt)
    before_ships = snapshot_shipments()
    before_notes = snapshot_notifications()
    rejected = reject_case(state, notes="phase4 eval hold")
    policy_hold = score_reject(
        rejected,
        before_shipments=before_ships,
        before_notifications=before_notes,
    )

    # Fresh recommend + approve → SWE
    reset_demo_fixtures()
    state2 = run_until_recommendation(case_id)
    assert state2.package is not None
    top_id = state2.package.top_option_id
    top = next(o for o in state2.all_options() if o.option_id == top_id)
    before = mock_sap_tm.get_shipment(top.shipment_id)
    assert before is not None
    approved = execute_approved(state2, build_approval(state2, top.option_id))
    swe = score_approve(
        approved,
        top,
        before_carrier=before.current_carrier,
        before_route=before.current_route,
    )

    eedq_approved = compute_eedq(
        impact_f1=impact.f1,
        csrq=csrq.csrq,
        faithfulness_x_clarity=recommendation.faithfulness_x_clarity,
        pipeline_integrity=pipeline.integrity,
        swe=swe.swe,
        approved=True,
    )
    eedq_hold = compute_eedq(
        impact_f1=impact.f1,
        csrq=csrq.csrq,
        faithfulness_x_clarity=recommendation.faithfulness_x_clarity,
        pipeline_integrity=pipeline.integrity,
        policy_hold_credit=policy_hold.policy_hold_credit,
        approved=False,
    )

    reset_demo_fixtures()

    return Phase4Report(
        case_id=case_id,
        impact=impact,
        csrq=csrq,
        recommendation=recommendation,
        pipeline=pipeline,
        swe_approve=swe,
        policy_hold=policy_hold,
        eedq_approved=eedq_approved,
        eedq_hold=eedq_hold,
        ttar_seconds=ttar,
    )


def report_as_dict(report: Phase4Report) -> dict[str, Any]:
    return {
        "case_id": report.case_id,
        "ttar_seconds": report.ttar_seconds,
        "impact": asdict(report.impact),
        "csrq": asdict(report.csrq),
        "recommendation": asdict(report.recommendation),
        "pipeline": asdict(report.pipeline),
        "swe_approve": asdict(report.swe_approve),
        "policy_hold": asdict(report.policy_hold),
        "eedq_approved": {
            "eedq": report.eedq_approved.eedq,
            "mode": report.eedq_approved.mode,
            "components": report.eedq_approved.components,
        },
        "eedq_hold": {
            "eedq": report.eedq_hold.eedq,
            "mode": report.eedq_hold.mode,
            "components": report.eedq_hold.components,
        },
    }
