"""Impact Agent metrics — Shipment Impact F1 + critical-miss rate."""

from __future__ import annotations

from dataclasses import dataclass

from schemas.models import CommodityType, Shipment

CRITICAL = {
    CommodityType.HAZMAT,
    CommodityType.TEMP_CONTROLLED,
    CommodityType.OVERSIZED,
}


@dataclass
class ImpactScores:
    precision: float
    recall: float
    f1: float
    critical_miss_rate: float
    predicted_ids: list[str]
    expected_ids: list[str]
    missed_critical_ids: list[str]


def shipment_impact_f1(
    predicted: list[Shipment] | list[str],
    expected_ids: list[str],
    *,
    all_shipments_by_id: dict[str, Shipment] | None = None,
) -> ImpactScores:
    pred_ids = {
        s.shipment_id if isinstance(s, Shipment) else str(s) for s in predicted
    }
    exp_ids = set(expected_ids)
    inter = pred_ids & exp_ids
    precision = len(inter) / len(pred_ids) if pred_ids else 0.0
    recall = len(inter) / len(exp_ids) if exp_ids else 0.0
    f1 = (
        0.0
        if precision + recall == 0
        else 2 * precision * recall / (precision + recall)
    )

    missed_critical: list[str] = []
    critical_expected = 0
    pred_ship_map: dict[str, Shipment] = {}
    if predicted and isinstance(predicted[0], Shipment):
        pred_ship_map = {s.shipment_id: s for s in predicted}  # type: ignore[misc]
    for sid in sorted(exp_ids):
        ship = None
        if all_shipments_by_id and sid in all_shipments_by_id:
            ship = all_shipments_by_id[sid]
        elif sid in pred_ship_map:
            ship = pred_ship_map[sid]
        if ship is None:
            continue
        if ship.commodity in CRITICAL:
            critical_expected += 1
            if sid not in pred_ids:
                missed_critical.append(sid)

    critical_miss_rate = (
        len(missed_critical) / critical_expected if critical_expected else 0.0
    )
    return ImpactScores(
        precision=precision,
        recall=recall,
        f1=f1,
        critical_miss_rate=critical_miss_rate,
        predicted_ids=sorted(pred_ids),
        expected_ids=sorted(exp_ids),
        missed_critical_ids=missed_critical,
    )
