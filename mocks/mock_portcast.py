"""Mock Portcast port congestion API."""

from __future__ import annotations

from schemas.fixtures import PortCongestionRecord
from schemas.models import DisruptionEvent, SignalSource

from mocks.json_store import load_json


def list_ports() -> list[PortCongestionRecord]:
    raw = load_json("port_congestion.json")
    return [PortCongestionRecord.model_validate(item) for item in raw]


def get_port(port_code: str) -> PortCongestionRecord | None:
    code = port_code.upper()
    for port in list_ports():
        if port.port_code.upper() == code:
            return port
    return None


def list_congested(min_score: float = 0.7) -> list[PortCongestionRecord]:
    return [p for p in list_ports() if p.congestion_score >= min_score]


def as_disruption_events(min_score: float = 0.7) -> list[DisruptionEvent]:
    events: list[DisruptionEvent] = []
    for port in list_congested(min_score):
        events.append(
            DisruptionEvent(
                event_id=f"PORT-{port.port_code}",
                source=SignalSource.PORTCAST,
                severity=port.congestion_score,
                summary=(
                    f"{port.port_name} congestion score {port.congestion_score:.2f}; "
                    f"berth wait {port.berth_wait_hours}h; queue {port.vessel_queue}"
                ),
                affected_port=port.port_code,
                detected_at=port.updated_at,
            )
        )
    return events
