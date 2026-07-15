"""Mock project44 exceptions, slots/rates, and notifications."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from schemas.fixtures import CarrierSlot, Project44Exception

from mocks.json_store import load_json, save_json


def list_exceptions() -> list[Project44Exception]:
    raw = load_json("project44_exceptions.json")
    return [Project44Exception.model_validate(item) for item in raw]


def get_exception(event_id: str) -> Project44Exception | None:
    for item in list_exceptions():
        if item.event_id == event_id:
            return item
    return None


def list_slots(shipment_id: str | None = None, available_only: bool = True) -> list[CarrierSlot]:
    raw = load_json("project44_slots.json")
    slots = [CarrierSlot.model_validate(item) for item in raw]
    if shipment_id:
        slots = [s for s in slots if s.shipment_id == shipment_id]
    if available_only:
        slots = [s for s in slots if s.available]
    return slots


def get_slot(slot_id: str) -> CarrierSlot | None:
    for slot in list_slots(available_only=False):
        if slot.slot_id == slot_id:
            return slot
    return None


def list_notifications() -> list[dict[str, Any]]:
    try:
        raw = load_json("project44_notifications.json")
    except FileNotFoundError:
        return []
    return list(raw)


def send_notification(
    *,
    shipment_id: str,
    carrier: str,
    message: str,
    approval_id: str,
    case_id: str,
) -> dict[str, Any]:
    """Append a carrier notification. Requires approval_id (HITL gate)."""
    if not approval_id:
        raise PermissionError("approval_id required before project44 notification write")
    note = {
        "notification_id": f"N-{shipment_id}-{int(datetime.now(tz=timezone.utc).timestamp())}",
        "shipment_id": shipment_id,
        "carrier": carrier,
        "message": message,
        "approval_id": approval_id,
        "case_id": case_id,
        "sent_at": datetime.now(tz=timezone.utc).isoformat(),
    }
    existing = list_notifications()
    existing.append(note)
    save_json("project44_notifications.json", existing)
    return note
