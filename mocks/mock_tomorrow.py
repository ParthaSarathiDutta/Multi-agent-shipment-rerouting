"""Mock Tomorrow.io FleetIQ weather signals."""

from __future__ import annotations

from schemas.fixtures import WeatherSignal
from schemas.models import SignalSource

from mocks.json_store import load_json


def list_weather_signals() -> list[WeatherSignal]:
    raw = load_json("weather_signals.json")
    return [WeatherSignal.model_validate(item) for item in raw]


def get_weather_signal(event_id: str) -> WeatherSignal | None:
    for signal in list_weather_signals():
        if signal.event_id == event_id:
            return signal
    return None


def list_severe_signals(min_severity: float = 0.7) -> list[WeatherSignal]:
    return [s for s in list_weather_signals() if s.severity >= min_severity]


def list_by_corridor(corridor: str) -> list[WeatherSignal]:
    return [
        s
        for s in list_weather_signals()
        if s.route_corridor and s.route_corridor.lower() == corridor.lower()
    ]


def as_disruption_events() -> list[WeatherSignal]:
    """Return weather signals normalized as disruption events (immutable copies)."""
    signals: list[WeatherSignal] = []
    for s in list_weather_signals():
        payload = s.model_dump()
        payload["source"] = SignalSource.TOMORROW_IO
        signals.append(WeatherSignal.model_validate(payload))
    return signals
