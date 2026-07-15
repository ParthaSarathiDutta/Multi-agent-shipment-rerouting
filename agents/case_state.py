"""In-memory disruption case state passed through the agent pipeline."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

from schemas.models import (
    ApprovalDecision,
    DisruptionEvent,
    ExecutionReceipt,
    RecommendationPackage,
    RerouteOption,
    Shipment,
)


@dataclass
class CaseState:
    case_id: str
    title: str = ""
    narrative: str = ""
    events: list[DisruptionEvent] = field(default_factory=list)
    shipments: list[Shipment] = field(default_factory=list)
    options_by_shipment: dict[str, list[RerouteOption]] = field(default_factory=dict)
    package: Optional[RecommendationPackage] = None
    approval: Optional[ApprovalDecision] = None
    receipt: Optional[ExecutionReceipt] = None

    @property
    def shipment_ids(self) -> list[str]:
        return [s.shipment_id for s in self.shipments]

    def all_options(self) -> list[RerouteOption]:
        opts: list[RerouteOption] = []
        for shipment_id in self.shipment_ids:
            opts.extend(self.options_by_shipment.get(shipment_id, []))
        return opts
