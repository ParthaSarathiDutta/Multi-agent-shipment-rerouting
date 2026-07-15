"""Gemini client helpers for generation and embeddings."""

from __future__ import annotations

import json
from functools import lru_cache
from typing import Any

from google import genai

from config import get_settings


@lru_cache
def get_gemini_client() -> genai.Client:
    settings = get_settings()
    return genai.Client(api_key=settings.require_gemini())


def generate_text(
    prompt: str,
    *,
    system: str | None = None,
    json_mode: bool = False,
    model: str | None = None,
) -> str:
    settings = get_settings()
    client = get_gemini_client()
    contents = prompt
    config: dict[str, Any] = {}
    if system:
        config["system_instruction"] = system
    if json_mode:
        config["response_mime_type"] = "application/json"

    response = client.models.generate_content(
        model=model or settings.gemini_llm_model,
        contents=contents,
        **({"config": config} if config else {}),
    )
    text = getattr(response, "text", None)
    if not text:
        raise RuntimeError("Gemini returned empty text")
    return text.strip()


def generate_json(
    prompt: str,
    *,
    system: str | None = None,
    model: str | None = None,
) -> dict[str, Any]:
    raw = generate_text(prompt, system=system, json_mode=True, model=model)
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        # Model sometimes wraps or appends text; extract first JSON object.
        start = raw.find("{")
        end = raw.rfind("}")
        if start >= 0 and end > start:
            return json.loads(raw[start : end + 1])
        raise


def embed_text(text: str, *, model: str | None = None) -> list[float]:
    settings = get_settings()
    client = get_gemini_client()
    result = client.models.embed_content(
        model=model or settings.gemini_embedding_model,
        contents=text,
    )
    values = None
    if hasattr(result, "embeddings") and result.embeddings:
        values = result.embeddings[0].values
    elif hasattr(result, "embedding"):
        values = result.embedding.values
    if values is None:
        raise RuntimeError("Unexpected embedding response from Gemini")
    return list(values)
