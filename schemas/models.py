"""Shared Pydantic models for disruption pipeline guardrails."""

from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field, model_validator


class SignalSource(str, Enum):
    TOMORROW_IO = "tomorrow_io"
    PORTCAST = "portcast"
    PROJECT44 = "project44"


class CommodityType(str, Enum):
    STANDARD = "standard"
    HAZMAT = "hazmat"
    TEMP_CONTROLLED = "temp_controlled"
    OVERSIZED = "oversized"


class DecisionAction(str, Enum):
    APPROVE = "approve"
    REJECT = "reject"


class DisruptionEvent(BaseModel):
    """Normalized disruption signal from any of the three synthetic sources."""

    event_id: str
    source: SignalSource
    severity: float = Field(ge=0.0, le=1.0)
    summary: str
    affected_region: Optional[str] = None
    affected_port: Optional[str] = None
    affected_carrier: Optional[str] = None
    route_corridor: Optional[str] = None
    detected_at: datetime = Field(default_factory=datetime.utcnow)


class Shipment(BaseModel):
    """Active load as represented in mock SAP TM."""

    shipment_id: str
    origin: str
    destination: str
    current_carrier: str
    current_route: str
    commodity: CommodityType = CommodityType.STANDARD
    hub: Optional[str] = None
    eta: Optional[datetime] = None
    delay_cost_per_hour_usd: float = Field(default=150.0, ge=0.0)
    status: str = "in_transit"


class RerouteOption(BaseModel):
    """A feasible alternative route/carrier candidate."""

    option_id: str
    shipment_id: str
    carrier: str
    route: str
    eta_hours: float = Field(gt=0.0)
    reroute_cost_usd: float = Field(ge=0.0)
    expected_delay_hours_if_noop: float = Field(ge=0.0)
    delay_cost_usd: float = Field(ge=0.0)
    rank_score: float = Field(
        description="Higher is better; typically delay_cost - reroute_cost"
    )
    constraint_notes: str = ""


class RecommendationPackage(BaseModel):
    """Coordinator-facing plain-language package."""

    case_id: str
    headline: str
    what_happened: str
    what_is_at_risk: str
    recommended_action: str
    alternatives_summary: str
    cost_snapshot: str
    constraints_applied: str
    affected_shipment_ids: list[str] = Field(min_length=1)
    options: list[RerouteOption] = Field(min_length=1)
    top_option_id: str

    @model_validator(mode="after")
    def top_option_must_exist(self) -> "RecommendationPackage":
        option_ids = {o.option_id for o in self.options}
        if self.top_option_id not in option_ids:
            raise ValueError(f"top_option_id '{self.top_option_id}' not in options")
        return self


class ApprovalDecision(BaseModel):
    """HITL gate payload — required before any mock SAP / project44 write."""

    case_id: str
    action: DecisionAction
    selected_option_id: Optional[str] = None
    decided_by: str = "coordinator"
    decided_at: datetime = Field(default_factory=datetime.utcnow)
    notes: str = ""

    @model_validator(mode="after")
    def approve_requires_option(self) -> "ApprovalDecision":
        if self.action == DecisionAction.APPROVE and not self.selected_option_id:
            raise ValueError("selected_option_id is required when action is approve")
        if self.action == DecisionAction.REJECT and self.selected_option_id:
            raise ValueError("selected_option_id must be empty when action is reject")
        return self


class ExecutionReceipt(BaseModel):
    """Audit record produced after a gated write."""

    receipt_id: str
    case_id: str
    approval: ApprovalDecision
    sap_shipment_ids_updated: list[str]
    project44_notifications: list[str]
    executed_at: datetime = Field(default_factory=datetime.utcnow)
    success: bool = True
    detail: str = ""
