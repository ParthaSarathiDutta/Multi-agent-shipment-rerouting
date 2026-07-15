"""Curated Gulf/Houston demo fixtures + optional Gemini generation hook."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from config import get_settings
from schemas.fixtures import (
    CannedScenario,
    CarrierSlot,
    ConstraintLists,
    GroundTruth,
    PortCongestionRecord,
    PreferredOptionRank,
    Project44Exception,
    WeatherSignal,
)
from schemas.models import CommodityType, Shipment, SignalSource

NOW = datetime(2026, 7, 14, 18, 0, 0, tzinfo=timezone.utc)

CARRIERS = {
    "FASTFRATE": "FastFrate Logistics",
    "GULFHAUL": "GulfHaul Freight",
    "MIDWESTEX": "Midwest Express",
    "COLDCHAIN": "ColdChain Partners",
    "HEAVYLIFT": "HeavyLift America",
    "COASTALRUN": "Coastal Run Transport",
    "TEXASLINK": "TexasLink Carriers",
    "NORTHSTAR": "NorthStar Freight",
}


def _iso(dt: datetime) -> str:
    return dt.isoformat()


def build_constraints() -> ConstraintLists:
    # FASTFRATE is cheap/attractive but excluded from hazmat — demonstrates filtering.
    return ConstraintLists(
        standard=[
            "COASTALRUN",
            "TEXASLINK",
            "NORTHSTAR",
            "MIDWESTEX",
            "FASTFRATE",
            "GULFHAUL",
        ],
        hazmat=["GULFHAUL", "MIDWESTEX", "CHEMHAUL"],
        temp_controlled=["COLDCHAIN", "MIDWESTEX", "FRESHLINE"],
        oversized=["HEAVYLIFT", "GULFHAUL", "BIGRIG"],
    )


def build_weather() -> list[WeatherSignal]:
    return [
        WeatherSignal(
            event_id="WTH-001",
            source=SignalSource.TOMORROW_IO,
            severity=0.92,
            summary="Hurricane risk along Gulf corridor; route-level weather risk elevated HOU-MSY-MEM",
            affected_region="US-Gulf",
            route_corridor="Gulf",
            detected_at=NOW,
            risk_score=0.92,
            event_type="hurricane",
        ),
        WeatherSignal(
            event_id="WTH-002",
            source=SignalSource.TOMORROW_IO,
            severity=0.35,
            summary="Moderate thunderstorms over Midwest — monitoring only",
            affected_region="US-Midwest",
            route_corridor="Midwest",
            detected_at=NOW,
            risk_score=0.35,
            event_type="thunderstorm",
        ),
        WeatherSignal(
            event_id="WTH-003",
            source=SignalSource.TOMORROW_IO,
            severity=0.15,
            summary="Clear conditions Southeast Asia lanes",
            affected_region="SE-Asia",
            detected_at=NOW,
            risk_score=0.15,
            event_type="clear",
        ),
    ]


def build_ports() -> list[PortCongestionRecord]:
    return [
        PortCongestionRecord(
            port_code="HOU",
            port_name="Port of Houston",
            congestion_score=0.88,
            berth_wait_hours=36.0,
            vessel_queue=14,
            terminal="Barbours Cut",
            updated_at=NOW,
        ),
        PortCongestionRecord(
            port_code="LAX",
            port_name="Port of Los Angeles",
            congestion_score=0.42,
            berth_wait_hours=12.0,
            vessel_queue=5,
            terminal="Pier 400",
            updated_at=NOW,
        ),
        PortCongestionRecord(
            port_code="NYN",
            port_name="Port of New York/Newark",
            congestion_score=0.31,
            berth_wait_hours=8.0,
            vessel_queue=3,
            terminal="Elizabeth",
            updated_at=NOW,
        ),
        PortCongestionRecord(
            port_code="SAV",
            port_name="Port of Savannah",
            congestion_score=0.25,
            berth_wait_hours=6.0,
            vessel_queue=2,
            terminal="Garden City",
            updated_at=NOW,
        ),
        PortCongestionRecord(
            port_code="SEA",
            port_name="Port of Seattle",
            congestion_score=0.18,
            berth_wait_hours=4.0,
            vessel_queue=1,
            terminal="T18",
            updated_at=NOW,
        ),
    ]


def build_exceptions() -> list[Project44Exception]:
    return [
        Project44Exception(
            event_id="P44X-001",
            source=SignalSource.PROJECT44,
            severity=0.8,
            summary="TEXASLINK reports capacity failure on Gulf outbound lanes",
            affected_carrier="TEXASLINK",
            affected_region="US-Gulf",
            route_corridor="Gulf",
            detected_at=NOW,
            exception_type="capacity_failure",
        ),
        Project44Exception(
            event_id="P44X-002",
            source=SignalSource.PROJECT44,
            severity=0.2,
            summary="Minor telematics delay on COASTALRUN — not material",
            affected_carrier="COASTALRUN",
            detected_at=NOW,
            exception_type="telematics_delay",
        ),
    ]


def build_shipments() -> list[Shipment]:
    """~40 loads; SHP-001..005 are Gulf/Houston affected."""
    specs: list[tuple[str, str, str, str, str, CommodityType, str, float]] = [
        # affected
        ("SHP-001", "HOU", "CHI", "GULFHAUL", "HOU-MSY-MEM-CHI", CommodityType.HAZMAT, "Houston", 220.0),
        ("SHP-002", "HOU", "ATL", "TEXASLINK", "HOU-MSY-ATL", CommodityType.STANDARD, "Houston", 150.0),
        ("SHP-003", "HOU", "DAL", "COLDCHAIN", "HOU-DAL", CommodityType.TEMP_CONTROLLED, "Houston", 180.0),
        ("SHP-004", "MSY", "MEM", "COASTALRUN", "MSY-GULF-MEM", CommodityType.STANDARD, "NewOrleans", 140.0),
        ("SHP-005", "HOU", "DEN", "HEAVYLIFT", "HOU-DAL-DEN", CommodityType.OVERSIZED, "Houston", 260.0),
        # unaffected filler
        ("SHP-006", "LAX", "PHX", "NORTHSTAR", "LAX-PHX", CommodityType.STANDARD, "LosAngeles", 120.0),
        ("SHP-007", "LAX", "SEA", "COASTALRUN", "LAX-SEA", CommodityType.STANDARD, "LosAngeles", 130.0),
        ("SHP-008", "SEA", "DEN", "MIDWESTEX", "SEA-DEN", CommodityType.STANDARD, "Seattle", 125.0),
        ("SHP-009", "NYN", "BOS", "NORTHSTAR", "NYN-BOS", CommodityType.STANDARD, "Newark", 110.0),
        ("SHP-010", "NYN", "CHI", "MIDWESTEX", "NYN-CHI", CommodityType.STANDARD, "Newark", 145.0),
        ("SHP-011", "SAV", "ATL", "COASTALRUN", "SAV-ATL", CommodityType.STANDARD, "Savannah", 115.0),
        ("SHP-012", "CHI", "MSP", "MIDWESTEX", "CHI-MSP", CommodityType.STANDARD, "Chicago", 120.0),
        ("SHP-013", "DAL", "OKC", "TEXASLINK", "DAL-OKC", CommodityType.STANDARD, "Dallas", 100.0),
        ("SHP-014", "DEN", "SLC", "NORTHSTAR", "DEN-SLC", CommodityType.STANDARD, "Denver", 118.0),
        ("SHP-015", "ATL", "MIA", "COASTALRUN", "ATL-MIA", CommodityType.STANDARD, "Atlanta", 130.0),
        ("SHP-016", "CHI", "DET", "MIDWESTEX", "CHI-DET", CommodityType.HAZMAT, "Chicago", 200.0),
        ("SHP-017", "SEA", "PDX", "COLDCHAIN", "SEA-PDX", CommodityType.TEMP_CONTROLLED, "Seattle", 160.0),
        ("SHP-018", "LAX", "LAS", "HEAVYLIFT", "LAX-LAS", CommodityType.OVERSIZED, "LosAngeles", 240.0),
        ("SHP-019", "PHX", "TUS", "FASTFRATE", "PHX-TUS", CommodityType.STANDARD, "Phoenix", 95.0),
        ("SHP-020", "MSP", "DFW", "MIDWESTEX", "MSP-DFW", CommodityType.STANDARD, "Minneapolis", 135.0),
        ("SHP-021", "BOS", "PHL", "NORTHSTAR", "BOS-PHL", CommodityType.STANDARD, "Boston", 105.0),
        ("SHP-022", "MIA", "JAX", "COASTALRUN", "MIA-JAX", CommodityType.STANDARD, "Miami", 112.0),
        ("SHP-023", "SLC", "BOI", "NORTHSTAR", "SLC-BOI", CommodityType.STANDARD, "SaltLake", 108.0),
        ("SHP-024", "DET", "CLE", "MIDWESTEX", "DET-CLE", CommodityType.STANDARD, "Detroit", 102.0),
        ("SHP-025", "ATL", "CLT", "COASTALRUN", "ATL-CLT", CommodityType.STANDARD, "Atlanta", 98.0),
        ("SHP-026", "CHI", "STL", "FASTFRATE", "CHI-STL", CommodityType.STANDARD, "Chicago", 90.0),
        ("SHP-027", "DFW", "AUS", "TEXASLINK", "DFW-AUS", CommodityType.STANDARD, "Dallas", 88.0),
        ("SHP-028", "SEA", "SPO", "NORTHSTAR", "SEA-SPO", CommodityType.STANDARD, "Seattle", 110.0),
        ("SHP-029", "LAX", "SAN", "COASTALRUN", "LAX-SAN", CommodityType.STANDARD, "LosAngeles", 85.0),
        ("SHP-030", "NYN", "BAL", "NORTHSTAR", "NYN-BAL", CommodityType.STANDARD, "Newark", 100.0),
        ("SHP-031", "MEM", "BNA", "MIDWESTEX", "MEM-BNA", CommodityType.STANDARD, "Memphis", 95.0),
        ("SHP-032", "DEN", "ABQ", "HEAVYLIFT", "DEN-ABQ", CommodityType.OVERSIZED, "Denver", 210.0),
        ("SHP-033", "CHI", "IND", "COLDCHAIN", "CHI-IND", CommodityType.TEMP_CONTROLLED, "Chicago", 155.0),
        ("SHP-034", "ATL", "BHM", "GULFHAUL", "ATL-BHM", CommodityType.HAZMAT, "Atlanta", 190.0),
        ("SHP-035", "PHX", "ELP", "TEXASLINK", "PHX-ELP", CommodityType.STANDARD, "Phoenix", 115.0),
        ("SHP-036", "SEA", "YVR", "NORTHSTAR", "SEA-YVR", CommodityType.STANDARD, "Seattle", 140.0),
        ("SHP-037", "MIA", "TPA", "COASTALRUN", "MIA-TPA", CommodityType.STANDARD, "Miami", 92.0),
        ("SHP-038", "DAL", "SAT", "FASTFRATE", "DAL-SAT", CommodityType.STANDARD, "Dallas", 80.0),
        ("SHP-039", "CHI", "MKE", "MIDWESTEX", "CHI-MKE", CommodityType.STANDARD, "Chicago", 86.0),
        ("SHP-040", "LAX", "SFO", "COASTALRUN", "LAX-SFO", CommodityType.STANDARD, "LosAngeles", 125.0),
    ]
    shipments: list[Shipment] = []
    for sid, origin, dest, carrier, route, commodity, hub, delay in specs:
        shipments.append(
            Shipment(
                shipment_id=sid,
                origin=origin,
                destination=dest,
                current_carrier=carrier,
                current_route=route,
                commodity=commodity,
                hub=hub,
                eta=NOW,
                delay_cost_per_hour_usd=delay,
                status="in_transit",
            )
        )
    return shipments


def build_slots() -> list[CarrierSlot]:
    """Slots for affected shipments; include FASTFRATE on hazmat to show constraint filter."""
    raw = [
        # SHP-001 hazmat — FASTFRATE cheap but NOT approved
        ("SLT-001A", "SHP-001", "FASTFRATE", "HOU-DAL-CHI", 30.0, 650.0, "Cheapest; not hazmat-approved"),
        ("SLT-001B", "SHP-001", "GULFHAUL", "HOU-MEM-CHI", 34.0, 980.0, "Hazmat approved"),
        ("SLT-001C", "SHP-001", "MIDWESTEX", "HOU-ATL-CHI", 38.0, 1100.0, "Hazmat approved"),
        ("SLT-001D", "SHP-001", "CHEMHAUL", "HOU-STL-CHI", 36.0, 1050.0, "Hazmat approved"),
        ("SLT-001E", "SHP-001", "NORTHSTAR", "HOU-STL-CHI", 40.0, 1200.0, "Not hazmat-approved"),
        # SHP-002 standard
        ("SLT-002A", "SHP-002", "FASTFRATE", "HOU-MSY-ATL", 28.0, 520.0, "Open slot"),
        ("SLT-002B", "SHP-002", "NORTHSTAR", "HOU-MEM-ATL", 32.0, 700.0, "Open slot"),
        ("SLT-002C", "SHP-002", "MIDWESTEX", "HOU-BHM-ATL", 36.0, 760.0, "Open slot"),
        ("SLT-002D", "SHP-002", "GULFHAUL", "HOU-ATL", 30.0, 800.0, "Open slot"),
        # SHP-003 temp
        ("SLT-003A", "SHP-003", "FASTFRATE", "HOU-DAL", 18.0, 400.0, "Not temp-approved"),
        ("SLT-003B", "SHP-003", "COLDCHAIN", "HOU-AUS-DAL", 22.0, 720.0, "Temp approved"),
        ("SLT-003C", "SHP-003", "MIDWESTEX", "HOU-FTW-DAL", 24.0, 780.0, "Temp approved"),
        ("SLT-003D", "SHP-003", "FRESHLINE", "HOU-WAC-DAL", 23.0, 740.0, "Temp approved"),
        ("SLT-003E", "SHP-003", "GULFHAUL", "HOU-DAL", 20.0, 850.0, "Not temp-approved"),
        # SHP-004 standard MSY-MEM
        ("SLT-004A", "SHP-004", "FASTFRATE", "MSY-JAN-MEM", 16.0, 380.0, "Open slot"),
        ("SLT-004B", "SHP-004", "GULFHAUL", "MSY-GULF-MEM", 18.0, 450.0, "Open slot"),
        ("SLT-004C", "SHP-004", "MIDWESTEX", "MSY-LIT-MEM", 20.0, 500.0, "Open slot"),
        ("SLT-004D", "SHP-004", "NORTHSTAR", "MSY-BNA-MEM", 22.0, 560.0, "Open slot"),
        # SHP-005 oversized
        ("SLT-005A", "SHP-005", "FASTFRATE", "HOU-OKC-DEN", 40.0, 900.0, "Not oversized-approved"),
        ("SLT-005B", "SHP-005", "HEAVYLIFT", "HOU-AMA-DEN", 42.0, 1400.0, "Oversized approved"),
        ("SLT-005C", "SHP-005", "GULFHAUL", "HOU-DAL-DEN", 44.0, 1500.0, "Oversized approved"),
        ("SLT-005D", "SHP-005", "BIGRIG", "HOU-OKC-DEN", 43.0, 1450.0, "Oversized approved"),
        ("SLT-005E", "SHP-005", "MIDWESTEX", "HOU-OKC-DEN", 46.0, 1600.0, "Not oversized-approved"),
    ]
    return [
        CarrierSlot(
            slot_id=sid,
            shipment_id=shp,
            carrier=carrier,
            route=route,
            available=True,
            eta_hours=eta,
            rate_usd=rate,
            capacity_notes=notes,
        )
        for sid, shp, carrier, route, eta, rate, notes in raw
    ]


def build_ground_truth() -> GroundTruth:
    # Preferred ranks among constraint-feasible options (exclude illegal carriers).
    return GroundTruth(
        case_id="CASE-GULF-HOU-001",
        affected_shipment_ids=["SHP-001", "SHP-002", "SHP-003", "SHP-004", "SHP-005"],
        preferred_option_ranks=[
            PreferredOptionRank(
                shipment_id="SHP-001",
                ranked_option_ids=["SLT-001B", "SLT-001D", "SLT-001C"],
            ),
            PreferredOptionRank(
                shipment_id="SHP-002",
                ranked_option_ids=["SLT-002A", "SLT-002B", "SLT-002C", "SLT-002D"],
            ),
            PreferredOptionRank(
                shipment_id="SHP-003",
                ranked_option_ids=["SLT-003B", "SLT-003D", "SLT-003C"],
            ),
            PreferredOptionRank(
                shipment_id="SHP-004",
                ranked_option_ids=["SLT-004A", "SLT-004B", "SLT-004C", "SLT-004D"],
            ),
            PreferredOptionRank(
                shipment_id="SHP-005",
                ranked_option_ids=["SLT-005B", "SLT-005D", "SLT-005C"],
            ),
        ],
    )


def build_canned_scenario() -> CannedScenario:
    return CannedScenario(
        case_id="CASE-GULF-HOU-001",
        title="Gulf hurricane risk + Port of Houston congestion",
        narrative=(
            "Severe Gulf weather (WTH-001) combined with Port of Houston congestion "
            "and TEXASLINK capacity failure threatens outbound Houston and Gulf-corridor loads."
        ),
        weather_event_ids=["WTH-001"],
        port_codes=["HOU"],
        project44_exception_ids=["P44X-001"],
        ground_truth_path="ground_truth.json",
    )


def _dump_models(models: list) -> list[dict]:
    return [m.model_dump(mode="json") for m in models]


def write_curated_fixtures(data_path: Path) -> None:
    data_path.mkdir(parents=True, exist_ok=True)
    payloads = {
        "weather_signals.json": _dump_models(build_weather()),
        "port_congestion.json": _dump_models(build_ports()),
        "project44_exceptions.json": _dump_models(build_exceptions()),
        "project44_slots.json": _dump_models(build_slots()),
        "sap_shipments.json": _dump_models(build_shipments()),
        "constraints.json": build_constraints().model_dump(mode="json"),
        "ground_truth.json": build_ground_truth().model_dump(mode="json"),
        "canned_scenario.json": build_canned_scenario().model_dump(mode="json"),
        "project44_notifications.json": [],
    }
    for name, payload in payloads.items():
        path = data_path / name
        with path.open("w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2, default=str)
            f.write("\n")
        print(f"wrote {path}")


def try_gemini_enrich(data_path: Path) -> None:
    """Optional: call Gemini 3.1 Flash-Lite to rewrite narrative fields if key present."""
    settings = get_settings()
    if not settings.gemini_api_key.strip():
        print("GEMINI_API_KEY missing — curated fixtures only (accepted Phase 1 fallback).")
        return
    try:
        from google import genai
    except ImportError:
        print("google-genai not installed — curated fixtures only.")
        return

    client = genai.Client(api_key=settings.require_gemini())
    scenario = json.loads((data_path / "canned_scenario.json").read_text())
    prompt = (
        "Rewrite this logistics disruption narrative in 2 plain sentences for ops coordinators. "
        "Return plain text only.\n\n" + scenario["narrative"]
    )
    response = client.models.generate_content(
        model=settings.gemini_data_model,
        contents=prompt,
    )
    text = (getattr(response, "text", None) or "").strip()
    if text:
        scenario["narrative"] = text
        scenario["generator"] = {
            "model": settings.gemini_data_model,
            "mode": "narrative_enrichment",
        }
        (data_path / "canned_scenario.json").write_text(
            json.dumps(scenario, indent=2) + "\n", encoding="utf-8"
        )
        print(f"enriched canned_scenario.json with {settings.gemini_data_model}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate Phase 1 synthetic fixtures")
    parser.add_argument(
        "--gemini",
        action="store_true",
        help="If GEMINI_API_KEY is set, enrich narrative via Gemini 3.1 Flash-Lite",
    )
    args = parser.parse_args()
    settings = get_settings()
    write_curated_fixtures(settings.data_path)
    if args.gemini:
        try_gemini_enrich(settings.data_path)
    print("done")


if __name__ == "__main__":
    main()
