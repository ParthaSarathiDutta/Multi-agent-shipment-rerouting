#!/usr/bin/env python3
"""Phase 1 smoke: fixtures + mocks + ground truth coherence."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from mocks import constraints, mock_portcast, mock_project44, mock_sap_tm, mock_tomorrow
from mocks.scenario import load_canned_scenario, load_ground_truth
from schemas.models import CommodityType


def main() -> None:
    scenario = load_canned_scenario()
    truth = load_ground_truth()
    print(f"Case: {scenario.case_id} — {scenario.title}")
    print(f"Narrative: {scenario.narrative}")
    print()

    weather = [mock_tomorrow.get_weather_signal(i) for i in scenario.weather_event_ids]
    ports = [mock_portcast.get_port(c) for c in scenario.port_codes]
    exceptions = [mock_project44.get_exception(i) for i in scenario.project44_exception_ids]
    assert all(weather), "missing weather events"
    assert all(ports), "missing ports"
    assert all(exceptions), "missing project44 exceptions"

    shipments = mock_sap_tm.list_shipments()
    print(f"Shipments loaded: {len(shipments)}")
    assert len(shipments) >= 40

    affected = truth.affected_shipment_ids
    print(f"Ground-truth affected ({len(affected)}): {affected}")
    for sid in affected:
        shp = mock_sap_tm.get_shipment(sid)
        assert shp is not None, f"missing shipment {sid}"
        slots = mock_project44.list_slots(sid)
        feasible = constraints.filter_slots_by_commodity(slots, shp.commodity)
        print(
            f"  {sid} commodity={shp.commodity.value} "
            f"slots={len(slots)} feasible={len(feasible)} "
            f"carriers={[s.carrier for s in feasible]}"
        )
        assert len(feasible) >= 3, f"need >=3 feasible options for {sid}"

    hazmat = mock_sap_tm.get_shipment("SHP-001")
    assert hazmat and hazmat.commodity == CommodityType.HAZMAT
    haz_slots = mock_project44.list_slots("SHP-001")
    assert any(s.carrier == "FASTFRATE" for s in haz_slots)
    assert not constraints.is_carrier_approved("FASTFRATE", CommodityType.HAZMAT)
    assert constraints.is_carrier_approved("GULFHAUL", CommodityType.HAZMAT)

    # Every shipment's current carrier must be allowed for its commodity
    for shp in shipments:
        assert constraints.is_carrier_approved(shp.current_carrier, shp.commodity), (
            f"{shp.shipment_id} carrier {shp.current_carrier} not approved for {shp.commodity}"
        )

    # Guarded writes
    try:
        mock_sap_tm.update_shipment_route(
            shipment_id="SHP-002",
            new_carrier="NORTHSTAR",
            new_route="HOU-MEM-ATL",
            approval_id="",
        )
        raise SystemExit("SAP write without approval should fail")
    except PermissionError:
        print("PASS SAP write blocked without approval")

    try:
        mock_project44.send_notification(
            shipment_id="SHP-002",
            carrier="NORTHSTAR",
            message="test",
            approval_id="",
            case_id=scenario.case_id,
        )
        raise SystemExit("project44 notify without approval should fail")
    except PermissionError:
        print("PASS project44 notify blocked without approval")

    print("Phase 1 smoke OK")


if __name__ == "__main__":
    main()
