"""Fixture-oriented schemas for synthetic data files."""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field

from schemas.models import CommodityType, DisruptionEvent, Shipment


class WeatherSignal(DisruptionEvent):
    """Tomorrow.io-style weather risk signal."""

    risk_score: float = Field(ge=0.0, le=1.0, default=0.0)
    event_type: str = "severe_weather"


class PortCongestionRecord(BaseModel):
    port_code: str
    port_name: str
    congestion_score: float = Field(ge=0.0, le=1.0)
    berth_wait_hours: float = Field(ge=0.0)
    vessel_queue: int = Field(ge=0)
    terminal: Optional[str] = None
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class Project44Exception(DisruptionEvent):
    """Carrier exception / capacity failure signal."""

    exception_type: str = "capacity_failure"


class CarrierSlot(BaseModel):
    slot_id: str
    shipment_id: str
    carrier: str
    route: str
    available: bool = True
    eta_hours: float = Field(gt=0.0)
    rate_usd: float = Field(ge=0.0)
    capacity_notes: str = ""


class ConstraintLists(BaseModel):
    standard: list[str]
    hazmat: list[str]
    temp_controlled: list[str]
    oversized: list[str]

    def for_commodity(self, commodity: CommodityType | str) -> list[str]:
        key = commodity.value if isinstance(commodity, CommodityType) else commodity
        mapping = {
            "standard": self.standard,
            "hazmat": self.hazmat,
            "temp_controlled": self.temp_controlled,
            "oversized": self.oversized,
        }
        if key not in mapping:
            raise KeyError(f"Unknown commodity: {key}")
        return list(mapping[key])


class PreferredOptionRank(BaseModel):
    shipment_id: str
    ranked_option_ids: list[str] = Field(min_length=1)


class GroundTruth(BaseModel):
    case_id: str
    affected_shipment_ids: list[str] = Field(min_length=1)
    preferred_option_ranks: list[PreferredOptionRank]


class CannedScenario(BaseModel):
    case_id: str
    title: str
    narrative: str
    weather_event_ids: list[str]
    port_codes: list[str]
    project44_exception_ids: list[str]
    ground_truth_path: str = "ground_truth.json"
