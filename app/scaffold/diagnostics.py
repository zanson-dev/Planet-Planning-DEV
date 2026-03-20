from __future__ import annotations

from flask import current_app, has_app_context


def _normalize_detail(detail) -> str:
    if isinstance(detail, Exception):
        return f"{type(detail).__name__}: {detail}"
    return str(detail)


def record_warning(app, bucket: str, component: str, detail, *, max_items: int = 20) -> dict:
    warning = {
        "component": component,
        "error": _normalize_detail(detail),
    }
    warnings = app.config.setdefault(bucket, [])
    warnings.append(warning)
    if len(warnings) > max_items:
        del warnings[:-max_items]
    return warning


def record_current_warning(bucket: str, component: str, detail, *, max_items: int = 20) -> dict | None:
    if not has_app_context():
        return None
    return record_warning(current_app, bucket, component, detail, max_items=max_items)


def get_warnings(app, bucket: str) -> list[dict]:
    return list(app.config.get(bucket) or [])
