from __future__ import annotations

from typing import Any, Dict

from dao.user_settings_dao import UserSettingsDAO


_ALLOWED_KEYS = {
    # appearance
    "theme_preset",  # "dark" | "darker"
    "accent",  # "#rrggbb"
    "font_family",  # string
    "font_size_px",  # number
    "reduce_motion",  # bool
    "high_contrast",  # bool
    # workspace
    "workspace_default_route",  # "/dashboard"
    "workspace_max_panels",  # number
}


def _coerce_bool(v) -> bool:
    if isinstance(v, bool):
        return v
    if isinstance(v, (int, float)):
        return bool(v)
    if isinstance(v, str):
        return v.strip().lower() in {"1", "true", "yes", "on"}
    return False


def _coerce_int(v, default=None):
    try:
        n = int(float(v))
    except Exception:
        return default
    return n


def _sanitize(settings: Dict[str, Any]) -> Dict[str, Any]:
    out: Dict[str, Any] = {}
    for k, v in (settings or {}).items():
        if k not in _ALLOWED_KEYS:
            continue
        if v is None:
            continue
        out[k] = v

    theme = str(out.get("theme_preset") or "").strip().lower()
    if theme not in {"dark", "darker"}:
        out.pop("theme_preset", None)
    else:
        out["theme_preset"] = theme

    accent = str(out.get("accent") or "").strip()
    if accent:
        if not (accent.startswith("#") and len(accent) in {4, 7}):
            out.pop("accent", None)

    font_family_val = out.get("font_family")
    font_family = str(font_family_val or "").strip() if font_family_val is not None else ""
    if font_family:
        out["font_family"] = font_family[:120]
    else:
        out.pop("font_family", None)

    fs = _coerce_int(out.get("font_size_px"), None)
    if fs is None:
        out.pop("font_size_px", None)
    else:
        out["font_size_px"] = max(12, min(20, fs))

    if "reduce_motion" in out:
        out["reduce_motion"] = _coerce_bool(out.get("reduce_motion"))
    if "high_contrast" in out:
        out["high_contrast"] = _coerce_bool(out.get("high_contrast"))

    route = str(out.get("workspace_default_route") or "").strip()
    if route:
        if not route.startswith("/"):
            out.pop("workspace_default_route", None)
        else:
            out["workspace_default_route"] = route[:200]
    else:
        out.pop("workspace_default_route", None)

    mp = _coerce_int(out.get("workspace_max_panels"), None)
    if mp is None:
        out.pop("workspace_max_panels", None)
    else:
        out["workspace_max_panels"] = max(1, min(8, mp))

    return out


class SettingsService:
    def __init__(self, db):
        self.dao = UserSettingsDAO(db)

    def get(self, user_id: int) -> Dict[str, Any]:
        return self.dao.get(user_id)

    def update(self, user_id: int, patch: Dict[str, Any]) -> Dict[str, Any]:
        current = self.dao.get(user_id)
        next_settings = dict(current)

        # Allow clearing keys by sending null/empty string.
        for k, v in (patch or {}).items():
            if k not in _ALLOWED_KEYS:
                continue
            if v is None:
                next_settings.pop(k, None)
            elif isinstance(v, str) and not v.strip():
                next_settings.pop(k, None)

        next_settings.update(_sanitize(patch or {}))
        self.dao.set(user_id, next_settings)
        return next_settings
