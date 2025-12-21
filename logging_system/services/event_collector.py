from __future__ import annotations

from datetime import datetime
from typing import Any

from .sanitizer import sanitize


ALLOWED_UI_EVENTS = {
    "button_click",
    "navigation",
    "form_submit",
    "invoice_action",
}


def normalize_ui_event(payload: dict[str, Any]) -> dict[str, Any]:
    now = datetime.utcnow().replace(microsecond=0).isoformat()
    ev = (payload or {}).get("event") or "ui_event"
    if ev not in ALLOWED_UI_EVENTS:
        ev = "ui_event"

    base = {
        "type": "ui_event",
        "event": ev,
        "route": (payload or {}).get("route"),
        "timestamp": (payload or {}).get("timestamp") or now,
        "element_id": (payload or {}).get("element_id"),
        "element_tag": (payload or {}).get("element_tag"),
        "action": (payload or {}).get("action"),
        "meta": (payload or {}).get("meta") or {},
    }
    return sanitize(base, allow_pii=False)

