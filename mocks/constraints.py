"""Approved-carrier constraint lists."""

from __future__ import annotations

from schemas.fixtures import ConstraintLists
from schemas.models import CommodityType

from mocks.json_store import load_json


def load_constraints() -> ConstraintLists:
    return ConstraintLists.model_validate(load_json("constraints.json"))


def approved_carriers(commodity: CommodityType | str) -> list[str]:
    return load_constraints().for_commodity(commodity)


def is_carrier_approved(carrier: str, commodity: CommodityType | str) -> bool:
    return carrier.upper() in {c.upper() for c in approved_carriers(commodity)}


def filter_slots_by_commodity(slots: list, commodity: CommodityType | str) -> list:
    """Filter objects that have a `.carrier` attribute."""
    allowed = {c.upper() for c in approved_carriers(commodity)}
    return [s for s in slots if getattr(s, "carrier", "").upper() in allowed]
