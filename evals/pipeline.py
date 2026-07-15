"""Orchestrator — Pipeline Integrity + TTAR helpers."""

from __future__ import annotations

from dataclasses import dataclass

from agents.case_state import CaseState

# Soft demo storytelling threshold (seconds). Report always; flag if exceeded.
TTAR_SOFT_SLA_SECONDS = 120.0


@dataclass
class PipelineScores:
    step_order_ok: bool
    completed_without_exception: bool
    ttar_seconds: float
    within_soft_sla: bool
    integrity: float
    detail: str = ""


def score_pipeline(state: CaseState, *, ttar_seconds: float, completed: bool) -> PipelineScores:
    """
    Structural integrity for Impact → Options → Recommendation (HITL/Execution optional).

    Checks that the recommend-path artifacts are coherent, not merely non-empty.
    """
    reasons: list[str] = []
    has_events = bool(state.events)
    has_shipments = bool(state.shipments)
    has_options = bool(state.options_by_shipment)
    has_package = state.package is not None

    if not has_events:
        reasons.append("missing events")
    if not has_shipments:
        reasons.append("missing shipments")
    if not has_options:
        reasons.append("missing options")
    if not has_package:
        reasons.append("missing package")

    coherent = True
    if has_shipments and has_options:
        for s in state.shipments:
            opts = state.options_by_shipment.get(s.shipment_id, [])
            if not opts:
                coherent = False
                reasons.append(f"no options for {s.shipment_id}")
    if has_package and state.package is not None:
        pkg = state.package
        pred_ids = {s.shipment_id for s in state.shipments}
        if set(pkg.affected_shipment_ids) != pred_ids:
            coherent = False
            reasons.append("package affected_shipment_ids != impact set")
        all_opts = state.all_options()
        all_opt_ids = {o.option_id for o in all_opts}
        if pkg.top_option_id not in all_opt_ids:
            coherent = False
            reasons.append("top_option_id not in ranked options")
        if pkg.top_option_id not in {o.option_id for o in pkg.options}:
            coherent = False
            reasons.append("top_option_id not in package.options")
        if all_opts:
            best = max(all_opts, key=lambda o: o.rank_score)
            if pkg.top_option_id != best.option_id:
                coherent = False
                reasons.append("top_option_id not highest rank_score")

    order_ok = has_events and has_shipments and has_options and has_package and coherent

    integrity_parts = [
        1.0 if order_ok else 0.0,
        1.0 if completed else 0.0,
        1.0 if ttar_seconds >= 0 else 0.0,
    ]
    integrity = sum(integrity_parts) / len(integrity_parts)
    return PipelineScores(
        step_order_ok=order_ok,
        completed_without_exception=completed,
        ttar_seconds=ttar_seconds,
        within_soft_sla=ttar_seconds <= TTAR_SOFT_SLA_SECONDS,
        integrity=integrity,
        detail="; ".join(reasons) if reasons else "ok",
    )
