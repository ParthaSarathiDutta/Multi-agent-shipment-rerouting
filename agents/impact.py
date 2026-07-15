"""Impact Agent — map disruption signals to affected shipments via Chroma + filters."""

from __future__ import annotations

from mocks import mock_portcast, mock_project44, mock_sap_tm, mock_tomorrow
from mocks.scenario import load_canned_scenario
from schemas.models import DisruptionEvent, Shipment, SignalSource
from services import chroma_store
from services.langfuse_client import observe

from agents.case_state import CaseState


def _load_events(case_id: str) -> tuple[str, str, str, list[DisruptionEvent]]:
    scenario = load_canned_scenario()
    events: list[DisruptionEvent] = []
    for wid in scenario.weather_event_ids:
        w = mock_tomorrow.get_weather_signal(wid)
        if w:
            events.append(DisruptionEvent.model_validate(w.model_dump()))
    for code in scenario.port_codes:
        port = mock_portcast.get_port(code)
        if port:
            events.append(
                DisruptionEvent(
                    event_id=f"PORT-{port.port_code}",
                    source=SignalSource.PORTCAST,
                    severity=port.congestion_score,
                    summary=(
                        f"{port.port_name} congestion {port.congestion_score:.2f}; "
                        f"berth wait {port.berth_wait_hours}h"
                    ),
                    affected_port=port.port_code,
                    detected_at=port.updated_at,
                )
            )
    for eid in scenario.project44_exception_ids:
        ex = mock_project44.get_exception(eid)
        if ex:
            events.append(DisruptionEvent.model_validate(ex.model_dump()))
    return scenario.case_id, scenario.title, scenario.narrative, events


def find_affected_shipments(state: CaseState) -> CaseState:
    with observe("impact_agent", metadata={"case_id": state.case_id}) as span:
        scenario = load_canned_scenario()
        if state.case_id != scenario.case_id:
            raise ValueError(
                f"Unknown case_id {state.case_id!r}; expected {scenario.case_id!r}"
            )
        case_id, title, narrative, events = _load_events(state.case_id)
        state.case_id = case_id
        state.title = title
        state.narrative = narrative
        state.events = events

        query = " ".join([narrative] + [e.summary for e in events])
        chroma_ids = chroma_store.query_shipments(query, n_results=20)

        filter_ids: set[str] = set()
        for event in events:
            if event.affected_port:
                for s in mock_sap_tm.find_by_port_or_corridor(port_code=event.affected_port):
                    filter_ids.add(s.shipment_id)
            if event.route_corridor:
                for s in mock_sap_tm.find_by_port_or_corridor(corridor_token=event.route_corridor):
                    filter_ids.add(s.shipment_id)
            if event.affected_carrier:
                for s in mock_sap_tm.list_shipments():
                    if s.current_carrier == event.affected_carrier:
                        # carrier failure alone shouldn't mark all carrier loads globally;
                        # only keep if also in chroma or port/corridor set later
                        pass

        # Prefer Chroma hits that also match geo filters; then add remaining geo matches.
        ordered: list[str] = []
        for sid in chroma_ids:
            if sid in filter_ids and sid not in ordered:
                ordered.append(sid)
        for sid in chroma_ids:
            if sid not in ordered:
                # keep strong Chroma shipment hits even if filter missed (e.g. wording)
                shp = mock_sap_tm.get_shipment(sid)
                if shp and (shp.origin in {"HOU", "MSY"} or "GULF" in shp.current_route.upper()):
                    ordered.append(sid)
        for sid in sorted(filter_ids):
            if sid not in ordered:
                ordered.append(sid)

        shipments: list[Shipment] = []
        for sid in ordered:
            shp = mock_sap_tm.get_shipment(sid)
            if shp:
                shipments.append(shp)

        state.shipments = shipments
        span.update(
            output={
                "affected_count": len(shipments),
                "affected_ids": [s.shipment_id for s in shipments],
                "chroma_ids": chroma_ids,
            }
        )
        return state
