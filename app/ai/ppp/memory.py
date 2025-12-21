"""PPP long-term memory storage helpers."""

from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any


BASE_DIR = Path(__file__).resolve().parent
MEMORY_DIR = BASE_DIR / "memory"


def _memory_path(kind: str) -> Path:
    """Resolve a memory file path for the given kind."""
    safe_kind = "".join(ch for ch in str(kind) if ch.isalnum() or ch in ("_", "-")).strip().lower()
    if not safe_kind:
        safe_kind = "memory"
    return MEMORY_DIR / f"{safe_kind}.json"


def _load_memory(kind: str) -> dict[str, Any]:
    """Load memory file contents or create a new memory structure."""
    path = _memory_path(kind)
    if not path.exists():
        return {"version": 1, "entries": []}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        data = {"version": 1, "entries": []}
    if not isinstance(data, dict):
        data = {"version": 1, "entries": []}
    data.setdefault("version", 1)
    data.setdefault("entries", [])
    if not isinstance(data["entries"], list):
        data["entries"] = []
    return data


def append_memory(kind: str, entry: dict[str, Any]) -> dict[str, Any]:
    """Append a memory entry to a versioned JSON file."""
    MEMORY_DIR.mkdir(parents=True, exist_ok=True)
    data = _load_memory(kind)
    payload = dict(entry)
    payload.setdefault("recorded_at", time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
    data["entries"].append(payload)
    path = _memory_path(kind)
    path.write_text(json.dumps(data, ensure_ascii=True, indent=2), encoding="utf-8")
    return payload


def record_preference(user_id: int | None, key: str, value: Any) -> dict[str, Any]:
    """Record a user preference update."""
    return append_memory(
        "user_preferences",
        {
            "user_id": user_id,
            "key": str(key),
            "value": value,
        },
    )


def record_pattern(kind: str, meta: dict[str, Any]) -> dict[str, Any]:
    """Record an observed pattern for PPP learning."""
    payload = {"kind": str(kind), **meta}
    # TODO: add aggregation to reduce duplicate pattern entries.
    return append_memory("observed_patterns", payload)
