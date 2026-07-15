"""UI copy and presentation helpers for non-technical coordinators."""

from __future__ import annotations

from typing import Any

from config import get_settings
from schemas.models import CommodityType, DisruptionEvent, RerouteOption, Shipment, SignalSource

SOURCE_PLAIN = {
    SignalSource.TOMORROW_IO: "Weather alert",
    SignalSource.PORTCAST: "Port congestion alert",
    SignalSource.PROJECT44: "Carrier capacity alert",
}

COMMODITY_PLAIN = {
    CommodityType.STANDARD: "Standard freight",
    CommodityType.HAZMAT: "Hazardous materials",
    CommodityType.TEMP_CONTROLLED: "Temperature-controlled",
    CommodityType.OVERSIZED: "Oversized / heavy",
}

CITY = {
    "HOU": "Houston",
    "CHI": "Chicago",
    "ATL": "Atlanta",
    "DAL": "Dallas",
    "DEN": "Denver",
    "MEM": "Memphis",
    "MSY": "New Orleans",
    "AMA": "Amarillo",
}

CARRIER = {
    "GULFHAUL": "GulfHaul Freight",
    "TEXASLINK": "TexasLink Carrier",
    "COASTALRUN": "CoastalRun Logistics",
    "HEAVYLIFT": "HeavyLift Transport",
    "COLDCHAIN": "ColdChain Express",
    "SAFEHAZ": "SafeHaz Certified",
}


def city(code: str) -> str:
    return CITY.get(code.upper(), code)


def carrier_name(code: str) -> str:
    return CARRIER.get(code.upper(), code.replace("_", " ").title())


def lane(origin: str, destination: str) -> str:
    return f"{city(origin)} → {city(destination)}"


def severity_words(score: float) -> str:
    if score >= 0.85:
        return "Critical"
    if score >= 0.65:
        return "High"
    if score >= 0.4:
        return "Elevated"
    return "Watch"


def max_severity(events: list[DisruptionEvent]) -> float:
    return max((e.severity for e in events), default=0.0)


def alerts_disagree(events: list[DisruptionEvent], *, spread: float = 0.25) -> bool:
    if len(events) < 2:
        return False
    scores = [e.severity for e in events]
    return (max(scores) - min(scores)) >= spread


def money(n: float) -> str:
    return f"${n:,.0f}"


def net_savings(o: RerouteOption) -> float:
    return o.delay_cost_usd - o.reroute_cost_usd


def langfuse_optional_link() -> tuple[str, str]:
    host = get_settings().langfuse_host.rstrip("/")
    return host, f"[Open technical run log]({host})"


def snapshot_shipment(s: Shipment) -> dict[str, Any]:
    return {
        "shipment_id": s.shipment_id,
        "current_carrier": s.current_carrier,
        "current_route": s.current_route,
        "status": s.status,
        "origin": s.origin,
        "destination": s.destination,
        "commodity": s.commodity.value if hasattr(s.commodity, "value") else str(s.commodity),
    }


def plain_before_after(before: dict[str, Any], after: dict[str, Any]) -> str:
    sid = after.get("shipment_id") or before.get("shipment_id")
    o = before.get("origin", "")
    d = before.get("destination", "")
    lane_txt = lane(o, d) if o and d else sid
    return (
        f"**{lane_txt}** (`{sid}`)  \n"
        f"- Was: **{carrier_name(str(before.get('current_carrier')))}** on "
        f"**{before.get('current_route')}**  \n"
        f"- Now: **{carrier_name(str(after.get('current_carrier')))}** on "
        f"**{after.get('current_route')}**"
    )


def option_choice_label(
    o: RerouteOption,
    shipment: Shipment | None,
    *,
    recommended: bool,
) -> str:
    tag = " ★ Suggested" if recommended else ""
    if shipment:
        head = f"{COMMODITY_PLAIN.get(shipment.commodity, shipment.commodity.value)} · {lane(shipment.origin, shipment.destination)}"
    else:
        head = o.shipment_id
    return (
        f"{head}{tag}  —  "
        f"move to {carrier_name(o.carrier)} via {o.route} "
        f"(~{o.eta_hours:.0f}h · reroute {money(o.reroute_cost_usd)} · "
        f"avoids ~{money(max(net_savings(o), 0))} delay risk)"
    )


def shipment_card_lines(s: Shipment) -> str:
    flag = COMMODITY_PLAIN.get(s.commodity, s.commodity.value)
    return (
        f"<strong>{flag}</strong> · {lane(s.origin, s.destination)}  \n"
        f"Now on <strong>{carrier_name(s.current_carrier)}</strong> "
        f"({s.current_route})  \n"
        f"Delay exposure about <strong>{money(s.delay_cost_per_hour_usd)}/hour</strong> if stuck  \n"
        f'<span class="muted">Reference {s.shipment_id}</span>'
    )


def comparison_rows(options: list[RerouteOption], shipments: list[Shipment], top_id: str) -> list[dict[str, Any]]:
    by_id = {s.shipment_id: s for s in shipments}
    rows: list[dict[str, Any]] = []
    for o in sorted(options, key=lambda x: x.rank_score, reverse=True):
        s = by_id.get(o.shipment_id)
        rows.append(
            {
                "Suggested": "★ Top pick" if o.option_id == top_id else "—",
                "Load": (
                    f"{COMMODITY_PLAIN.get(s.commodity, '')} · {lane(s.origin, s.destination)}"
                    if s
                    else o.shipment_id
                ),
                "New carrier": carrier_name(o.carrier),
                "New route": o.route,
                "ETA (h)": round(o.eta_hours, 0),
                "Reroute cost": money(o.reroute_cost_usd),
                "Delay if we wait": money(o.delay_cost_usd),
                "Est. savings": money(max(net_savings(o), 0)),
                "Why safe": o.constraint_notes or "Approved-carrier rules passed",
            }
        )
    return rows


def preview_change(shipment: Shipment, option: RerouteOption) -> str:
    return (
        f"**If you approve this option**  \n"
        f"- Load: {COMMODITY_PLAIN.get(shipment.commodity, shipment.commodity.value)} · "
        f"{lane(shipment.origin, shipment.destination)}  \n"
        f"- Change carrier: **{carrier_name(shipment.current_carrier)}** → "
        f"**{carrier_name(option.carrier)}**  \n"
        f"- Change route: **{shipment.current_route}** → **{option.route}**  \n"
        f"- ETA ~{option.eta_hours:.0f}h · reroute {money(option.reroute_cost_usd)} · "
        f"avoids ~{money(max(net_savings(option), 0))} delay risk  \n"
        f"- Nothing is written until you click Approve."
    )
