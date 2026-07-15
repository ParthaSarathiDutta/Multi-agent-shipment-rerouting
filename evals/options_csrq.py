"""Options Agent — Constraint-Safe Rank Quality (CSRQ)."""

from __future__ import annotations

import math
from dataclasses import dataclass

from mocks import constraints, mock_project44
from schemas.fixtures import PreferredOptionRank
from schemas.models import RerouteOption, Shipment


@dataclass
class CSRQScores:
    constraint_compliance: float
    slot_feasibility: float
    ndcg_at_3: float
    csrq: float
    violation_count: int
    hard_fail: bool


def _dcg(relevances: list[float]) -> float:
    return sum(rel / math.log2(idx + 2) for idx, rel in enumerate(relevances))


def ndcg_at_k(predicted_ids: list[str], ideal_ids: list[str], *, k: int = 3) -> float:
    ideal = ideal_ids[:k]
    if not ideal:
        return 1.0
    grades = {oid: float(k - i) for i, oid in enumerate(ideal)}
    pred_rels = [grades.get(oid, 0.0) for oid in predicted_ids[:k]]
    ideal_rels = [grades[oid] for oid in ideal]
    idcg = _dcg(ideal_rels)
    if idcg <= 0:
        return 1.0
    return _dcg(pred_rels) / idcg


def compute_csrq(
    shipments: list[Shipment],
    options_by_shipment: dict[str, list[RerouteOption]],
    preferred_ranks: list[PreferredOptionRank],
) -> CSRQScores:
    preferred = {p.shipment_id: p.ranked_option_ids for p in preferred_ranks}
    total_opts = 0
    compliant = 0
    feasible = 0
    violations = 0
    ndcgs: list[float] = []

    for shipment in shipments:
        opts = options_by_shipment.get(shipment.shipment_id, [])
        for opt in opts:
            total_opts += 1
            if constraints.is_carrier_approved(opt.carrier, shipment.commodity):
                compliant += 1
            else:
                violations += 1
            slot = mock_project44.get_slot(opt.option_id)
            if (
                slot is not None
                and slot.shipment_id == opt.shipment_id
                and slot.available
            ):
                feasible += 1
        ideal = preferred.get(shipment.shipment_id)
        if ideal:
            pred_ids = [o.option_id for o in opts]
            ndcgs.append(ndcg_at_k(pred_ids, ideal, k=3))

    compliance = compliant / total_opts if total_opts else 0.0
    feasibility = feasible / total_opts if total_opts else 0.0
    ndcg = sum(ndcgs) / len(ndcgs) if ndcgs else 0.0
    hard_fail = violations > 0
    if hard_fail:
        csrq = 0.0
    else:
        csrq = (compliance + feasibility + ndcg) / 3.0

    return CSRQScores(
        constraint_compliance=compliance,
        slot_feasibility=feasibility,
        ndcg_at_3=ndcg,
        csrq=csrq,
        violation_count=violations,
        hard_fail=hard_fail,
    )
