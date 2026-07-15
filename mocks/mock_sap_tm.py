"""Mock SAP TM shipment system of record."""

from __future__ import annotations

from typing import Any

from schemas.models import Shipment

from mocks.json_store import load_json, save_json


def list_shipments() -> list[Shipment]:
    raw = load_json("sap_shipments.json")
    return [Shipment.model_validate(item) for item in raw]


def get_shipment(shipment_id: str) -> Shipment | None:
    for shipment in list_shipments():
        if shipment.shipment_id == shipment_id:
            return shipment
    return None


def find_by_port_or_corridor(
    *,
    port_code: str | None = None,
    corridor_token: str | None = None,
) -> list[Shipment]:
    """Simple impact helper: match origin/hub/route substrings."""
    matches: list[Shipment] = []
    port = (port_code or "").upper()
    token = (corridor_token or "").upper()
    for shipment in list_shipments():
        hay = " ".join(
            [
                shipment.origin,
                shipment.destination,
                shipment.current_route,
                shipment.hub or "",
            ]
        ).upper()
        if port and (shipment.origin.upper() == port or port in hay):
            matches.append(shipment)
            continue
        if token and token in hay:
            matches.append(shipment)
    # de-dupe preserving order
    seen: set[str] = set()
    unique: list[Shipment] = []
    for s in matches:
        if s.shipment_id not in seen:
            seen.add(s.shipment_id)
            unique.append(s)
    return unique


def update_shipment_route(
    *,
    shipment_id: str,
    new_carrier: str,
    new_route: str,
    approval_id: str,
) -> Shipment:
    """Guarded write — approval_id required (Phase 2 Execution Agent supplies it)."""
    if not approval_id:
        raise PermissionError("approval_id required before SAP TM write")
    shipments = list_shipments()
    updated: Shipment | None = None
    payload: list[dict[str, Any]] = []
    for shipment in shipments:
        data = shipment.model_dump(mode="json")
        if shipment.shipment_id == shipment_id:
            data["current_carrier"] = new_carrier
            data["current_route"] = new_route
            data["status"] = "rerouted"
            updated = Shipment.model_validate(data)
        payload.append(data)
    if updated is None:
        raise KeyError(f"Shipment not found: {shipment_id}")
    save_json("sap_shipments.json", payload)
    return updated
