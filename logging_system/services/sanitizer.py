from __future__ import annotations

import hashlib
import re
from typing import Any


SENSITIVE_KEYS = {
    "password",
    "pass",
    "pwd",
    "secret",
    "token",
    "access_token",
    "refresh_token",
    "authorization",
    "cookie",
    "set-cookie",
    "session",
    "sessionid",
    "api_key",
    "apikey",
    "smtp_password",
    "imap_password",
    "email_body",
    "body",
    "html",
    "pdf",
    "file",
    "attachment",
}

PII_KEYS = {
    "email",
    "email_address",
    "phone",
    "phone_number",
    "fullname",
    "name",
    "address",
    "customer_email",
    "customer_address",
    "supplier_email",
}

_EMAIL_RE = re.compile(r"([A-Z0-9._%+-]+)@([A-Z0-9.-]+\.[A-Z]{2,})", re.IGNORECASE)
_BEARER_RE = re.compile(r"\bBearer\s+[A-Za-z0-9._~+/=-]+\b", re.IGNORECASE)
_CC_RE = re.compile(r"\b(?:\d[ -]*?){13,19}\b")


def stable_hash(value: str, *, salt: str) -> str:
    h = hashlib.sha256()
    h.update((salt or "").encode("utf-8"))
    h.update(b":")
    h.update((value or "").encode("utf-8"))
    return h.hexdigest()


def _sanitize_string(value: str) -> str:
    if not value:
        return value
    v = _BEARER_RE.sub("Bearer [REDACTED]", value)
    v = _EMAIL_RE.sub("[REDACTED_EMAIL]", v)
    if _CC_RE.search(v):
        v = _CC_RE.sub("[REDACTED_CARD]", v)
    if len(v) > 500:
        v = v[:500] + "..."
    return v


def sanitize(value: Any, *, allow_pii: bool = False, depth: int = 0) -> Any:
    if depth > 6:
        return "[TRUNCATED]"
    if value is None:
        return None
    if isinstance(value, (int, float, bool)):
        return value
    if isinstance(value, bytes):
        return f"[BYTES:{len(value)}]"
    if isinstance(value, str):
        return _sanitize_string(value)
    if isinstance(value, list):
        return [sanitize(v, allow_pii=allow_pii, depth=depth + 1) for v in value[:50]]
    if isinstance(value, tuple):
        return [sanitize(v, allow_pii=allow_pii, depth=depth + 1) for v in list(value)[:50]]
    if isinstance(value, dict):
        out: dict[str, Any] = {}
        for k, v in list(value.items())[:200]:
            key = str(k)
            key_lower = key.lower()
            if key_lower in SENSITIVE_KEYS:
                out[key] = "[REDACTED]"
                continue
            if (not allow_pii) and (key_lower in PII_KEYS):
                out[key] = "[REDACTED_PII]"
                continue
            out[key] = sanitize(v, allow_pii=allow_pii, depth=depth + 1)
        return out
    try:
        return _sanitize_string(str(value))
    except Exception:
        return "[UNSERIALIZABLE]"
