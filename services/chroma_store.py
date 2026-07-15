"""ChromaDB access for disruption fixture retrieval."""

from __future__ import annotations

from functools import lru_cache

import chromadb

from config import get_settings
from services.gemini_client import embed_text

COLLECTION = "disruption_fixtures"


@lru_cache
def get_collection():
    settings = get_settings()
    client = chromadb.PersistentClient(path=str(settings.chroma_persist_path))
    return client.get_or_create_collection(COLLECTION)


def query_shipments(query_text: str, *, n_results: int = 15) -> list[str]:
    """Return shipment_ids retrieved from Chroma for a disruption query."""
    collection = get_collection()
    if collection.count() == 0:
        raise RuntimeError(
            "Chroma collection is empty. Run: python scripts/index_chroma.py --index"
        )
    embedding = embed_text(query_text)
    result = collection.query(
        query_embeddings=[embedding],
        n_results=min(n_results, max(collection.count(), 1)),
        include=["metadatas", "documents", "distances"],
    )
    shipment_ids: list[str] = []
    metadatas = (result.get("metadatas") or [[]])[0]
    for meta in metadatas:
        if not meta:
            continue
        if meta.get("type") == "shipment" and meta.get("shipment_id"):
            sid = meta["shipment_id"]
            if sid not in shipment_ids:
                shipment_ids.append(sid)
    return shipment_ids
