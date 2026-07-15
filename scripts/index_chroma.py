"""Optional ChromaDB indexing for fixture retrieval (Phase 1 stretch)."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from config import get_settings


def index_fixtures() -> int:
    """Embed shipment/signal summaries into Chroma. Requires Gemini API key."""
    settings = get_settings()
    if not settings.gemini_api_key.strip():
        print(
            "WAIVER: GEMINI_API_KEY missing — Chroma indexing skipped. "
            "Phase 2 Impact Agent can use filter-based matching."
        )
        return 0

    try:
        import chromadb
        from google import genai
    except ImportError as exc:
        print(f"WAIVER: dependency missing ({exc}) — Chroma indexing skipped.")
        return 0

    from mocks import mock_portcast, mock_project44, mock_sap_tm, mock_tomorrow

    client = genai.Client(api_key=settings.require_gemini())
    chroma = chromadb.PersistentClient(path=str(settings.chroma_persist_path))
    collection = chroma.get_or_create_collection("disruption_fixtures")

    docs: list[str] = []
    ids: list[str] = []
    metadatas: list[dict] = []

    for s in mock_sap_tm.list_shipments():
        ids.append(f"shipment-{s.shipment_id}")
        docs.append(
            f"Shipment {s.shipment_id} {s.origin}->{s.destination} "
            f"carrier {s.current_carrier} route {s.current_route} commodity {s.commodity.value}"
        )
        metadatas.append({"type": "shipment", "shipment_id": s.shipment_id})

    for w in mock_tomorrow.list_weather_signals():
        ids.append(f"weather-{w.event_id}")
        docs.append(f"Weather {w.event_id}: {w.summary}")
        metadatas.append({"type": "weather", "event_id": w.event_id})

    for p in mock_portcast.list_ports():
        ids.append(f"port-{p.port_code}")
        docs.append(
            f"Port {p.port_name} ({p.port_code}) congestion {p.congestion_score} "
            f"wait {p.berth_wait_hours}h"
        )
        metadatas.append({"type": "port", "port_code": p.port_code})

    for e in mock_project44.list_exceptions():
        ids.append(f"exception-{e.event_id}")
        docs.append(f"Exception {e.event_id}: {e.summary}")
        metadatas.append({"type": "exception", "event_id": e.event_id})

    # Embed in batches via Gemini Embedding 2
    embeddings: list[list[float]] = []
    for doc in docs:
        result = client.models.embed_content(
            model=settings.gemini_embedding_model,
            contents=doc,
        )
        # google-genai response shapes vary; handle common forms
        values = None
        if hasattr(result, "embeddings") and result.embeddings:
            values = result.embeddings[0].values
        elif hasattr(result, "embedding"):
            values = result.embedding.values
        if values is None:
            raise RuntimeError("Unexpected embedding response shape from Gemini")
        embeddings.append(list(values))

    collection.upsert(ids=ids, documents=docs, metadatas=metadatas, embeddings=embeddings)
    print(f"Indexed {len(ids)} docs into Chroma at {settings.chroma_persist_path}")
    return len(ids)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--index", action="store_true", help="Run Chroma indexing")
    args = parser.parse_args()
    if args.index:
        index_fixtures()
    else:
        print("Pass --index to attempt Chroma indexing (requires GEMINI_API_KEY).")


if __name__ == "__main__":
    main()
