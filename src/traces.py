"""Trazabilidad de ejecuciones y decisiones."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .config import BASE_DIR, get_settings

SENSITIVE_KEYS = {"api_key", "openrouter_api_key", "authorization", "password", "token", "secret"}


def _sanitize(obj: Any) -> Any:
    if isinstance(obj, dict):
        clean = {}
        for k, v in obj.items():
            if str(k).lower() in SENSITIVE_KEYS:
                clean[k] = "[REDACTED]"
            else:
                clean[k] = _sanitize(v)
        return clean
    if isinstance(obj, list):
        return [_sanitize(v) for v in obj]
    return obj


def trace_dir() -> Path:
    settings = get_settings()
    path = BASE_DIR / settings.trace_dir
    path.mkdir(parents=True, exist_ok=True)
    return path


def write_trace(event_type: str, payload: dict[str, Any], subdir: str = "") -> Path:
    ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    base = trace_dir() / subdir if subdir else trace_dir()
    base.mkdir(parents=True, exist_ok=True)
    path = base / f"{ts}_{event_type}.json"
    record = {
        "timestamp_utc": ts,
        "event_type": event_type,
        "payload": _sanitize(payload),
    }
    path.write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")
    return path


def list_traces(limit: int = 50) -> list[Path]:
    base = trace_dir()
    files = sorted(base.rglob("*.json"), key=lambda p: p.stat().st_mtime, reverse=True)
    return files[:limit]


def read_trace(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))
