from __future__ import annotations

import secrets
from hmac import compare_digest

from flask import current_app, request, session


CSRF_SESSION_KEY = "_csrf_token"


def csrf_enabled() -> bool:
    try:
        return bool(current_app.config.get("CSRF_ENABLED", True))
    except Exception:
        return True


def get_csrf_token() -> str:
    token = session.get(CSRF_SESSION_KEY)
    if not token:
        token = secrets.token_urlsafe(32)
        session[CSRF_SESSION_KEY] = token
    return str(token)


def request_csrf_token() -> str | None:
    header_token = request.headers.get("X-CSRF-Token")
    if header_token:
        return header_token
    form_token = request.form.get("csrf_token")
    if form_token:
        return form_token
    json_payload = request.get_json(silent=True) or {}
    token = json_payload.get("csrf_token")
    return str(token) if token else None


def validate_csrf() -> bool:
    if not csrf_enabled():
        return True
    expected = session.get(CSRF_SESSION_KEY)
    provided = request_csrf_token()
    if not expected or not provided:
        return False
    return compare_digest(str(expected), str(provided))
