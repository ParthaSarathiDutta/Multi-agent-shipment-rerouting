"""Langfuse tracing helpers (SDK v4) with local fallback if credentials fail."""

from __future__ import annotations

import json
from contextlib import contextmanager, nullcontext
from dataclasses import dataclass, field
from datetime import datetime, timezone
from functools import lru_cache
from pathlib import Path
from typing import Any, Iterator

from config import ROOT_DIR, get_settings

_auth_ok: bool | None = None
_auth_error: str | None = None
_local_spans: list[dict[str, Any]] = []


class LangfuseNotConfiguredError(RuntimeError):
    pass


@dataclass
class _LocalSpan:
    name: str
    metadata: dict[str, Any] = field(default_factory=dict)
    output: Any = None
    input: Any = None
    model: str | None = None

    def update(self, **kwargs: Any) -> None:
        if "metadata" in kwargs and kwargs["metadata"]:
            self.metadata.update(kwargs["metadata"])
        if "output" in kwargs:
            self.output = kwargs["output"]
        if "input" in kwargs:
            self.input = kwargs["input"]
        if "model" in kwargs:
            self.model = kwargs["model"]


@lru_cache
def get_langfuse():
    settings = get_settings()
    if not settings.langfuse_enabled:
        raise LangfuseNotConfiguredError(
            "Langfuse keys missing. Set LANGFUSE_PUBLIC_KEY and LANGFUSE_SECRET_KEY in .env"
        )
    from langfuse import Langfuse

    return Langfuse(
        public_key=settings.langfuse_public_key,
        secret_key=settings.langfuse_secret_key,
        host=settings.langfuse_host,
    )


def langfuse_status() -> tuple[bool, str | None]:
    """Return (ok, error_message)."""
    global _auth_ok, _auth_error
    if _auth_ok is not None:
        return _auth_ok, _auth_error
    try:
        lf = get_langfuse()
        ok = lf.auth_check()
        if not ok:
            _auth_ok = False
            _auth_error = "auth_check returned False"
        else:
            _auth_ok = True
            _auth_error = None
    except Exception as exc:  # noqa: BLE001
        _auth_ok = False
        _auth_error = str(exc)
    return _auth_ok, _auth_error


def require_langfuse_auth() -> None:
    ok, err = langfuse_status()
    if not ok:
        raise LangfuseNotConfiguredError(
            f"Langfuse auth failed: {err}. "
            "Update LANGFUSE_* in .env and confirm LANGFUSE_HOST matches your project region."
        )


def _persist_local_span(span: _LocalSpan) -> None:
    entry = {
        "name": span.name,
        "metadata": span.metadata,
        "input": span.input,
        "output": span.output,
        "model": span.model,
        "at": datetime.now(tz=timezone.utc).isoformat(),
        "mode": "local_fallback",
    }
    _local_spans.append(entry)
    path = ROOT_DIR / "data" / "langfuse_local_spans.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    existing: list[dict[str, Any]] = []
    if path.exists():
        try:
            existing = json.loads(path.read_text())
            if not isinstance(existing, list):
                existing = []
        except json.JSONDecodeError:
            existing = []
    existing.append(entry)
    path.write_text(json.dumps(existing, indent=2, default=str) + "\n")


@contextmanager
def observe(
    name: str,
    *,
    as_type: str = "span",
    metadata: dict[str, Any] | None = None,
) -> Iterator[Any]:
    ok, err = langfuse_status()
    if ok:
        lf = get_langfuse()
        with lf.start_as_current_observation(as_type=as_type, name=name) as obs:
            if metadata:
                obs.update(metadata=metadata)
            yield obs
        return

    # Credentials present but invalid, or missing — keep pipeline running with local spans.
    span = _LocalSpan(name=name, metadata=dict(metadata or {}))
    if err:
        span.metadata["langfuse_error"] = err[:200]
    try:
        yield span
    finally:
        _persist_local_span(span)


def flush() -> None:
    ok, _ = langfuse_status()
    if ok:
        get_langfuse().flush()
