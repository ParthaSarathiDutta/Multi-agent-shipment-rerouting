"""Options Agent — constraint-safe slot ranking by delay vs reroute cost."""

from __future__ import annotations

from mocks import constraints, mock_portcast, mock_project44
from schemas.models import RerouteOption
from services.langfuse_client import observe

from agents.case_state import CaseState

# Default delay hours if weather/port does not provide a better estimate.
DEFAULT_DELAY_HOURS = 48.0


def _expected_delay_hours(state: CaseState) -> float:
    waits = []
    for event in state.events:
        if event.source.value == "portcast" and event.affected_port:
            port = mock_portcast.get_port(event.affected_port)
            if port:
                waits.append(float(port.berth_wait_hours))
        if event.source.value == "tomorrow_io":
            waits.append(DEFAULT_DELAY_HOURS * float(event.severity))
    if not waits:
        return DEFAULT_DELAY_HOURS
    return max(DEFAULT_DELAY_HOURS * 0.5, max(waits))


def rank_options(state: CaseState, *, top_n: int = 3) -> CaseState:
    with observe("options_agent", metadata={"case_id": state.case_id}) as span:
        delay_hours = _expected_delay_hours(state)
        options_by_shipment: dict[str, list[RerouteOption]] = {}

        for shipment in state.shipments:
            slots = mock_project44.list_slots(shipment.shipment_id)
            feasible = constraints.filter_slots_by_commodity(slots, shipment.commodity)
            ranked: list[RerouteOption] = []
            for slot in feasible:
                # Skip no-op plans that match the current carrier+route exactly
                if (
                    slot.carrier == shipment.current_carrier
                    and slot.route == shipment.current_route
                ):
                    continue
                delay_cost = shipment.delay_cost_per_hour_usd * delay_hours
                reroute_cost = float(slot.rate_usd)
                rank_score = delay_cost - reroute_cost
                ranked.append(
                    RerouteOption(
                        option_id=slot.slot_id,
                        shipment_id=shipment.shipment_id,
                        carrier=slot.carrier,
                        route=slot.route,
                        eta_hours=float(slot.eta_hours),
                        reroute_cost_usd=reroute_cost,
                        expected_delay_hours_if_noop=delay_hours,
                        delay_cost_usd=delay_cost,
                        rank_score=rank_score,
                        constraint_notes=f"Approved for {shipment.commodity.value}",
                    )
                )
            ranked.sort(key=lambda o: o.rank_score, reverse=True)
            top = ranked[:top_n]
            # Guard: zero violations
            for opt in top:
                if not constraints.is_carrier_approved(opt.carrier, shipment.commodity):
                    raise RuntimeError(
                        f"Constraint violation: {opt.carrier} not approved for {shipment.commodity}"
                    )
            options_by_shipment[shipment.shipment_id] = top

        state.options_by_shipment = options_by_shipment
        span.update(
            output={
                "shipments": {
                    sid: [o.option_id for o in opts]
                    for sid, opts in options_by_shipment.items()
                },
                "delay_hours": delay_hours,
                "formula": "rank_score = delay_cost_per_hour * expected_delay_hours - reroute_cost",
            }
        )
        return state
