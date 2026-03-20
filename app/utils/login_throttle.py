from __future__ import annotations

import time
from typing import Any


def _bucket_store(app: Any) -> dict[str, dict[str, float | int]]:
    store = app.extensions.setdefault("login_throttle", {})
    if not isinstance(store, dict):
        store = {}
        app.extensions["login_throttle"] = store
    return store


def _bucket_key(username: str | None, remote_addr: str | None) -> str:
    safe_username = (username or "").strip().lower()[:120]
    safe_ip = (remote_addr or "unknown").strip()[:120]
    return f"{safe_ip}|{safe_username}"


def _prune_bucket(store: dict[str, dict[str, float | int]], now: float) -> None:
    stale_keys = [
        key
        for key, item in store.items()
        if float(item.get("window_started_at") or 0) + float(item.get("window_seconds") or 0) < now
        and float(item.get("blocked_until") or 0) < now
    ]
    for key in stale_keys:
        store.pop(key, None)


def check_login_allowed(app: Any, *, username: str | None, remote_addr: str | None) -> dict[str, Any]:
    store = _bucket_store(app)
    now = time.time()
    _prune_bucket(store, now)
    key = _bucket_key(username, remote_addr)
    item = store.get(key) or {}
    blocked_until = float(item.get("blocked_until") or 0)
    if blocked_until > now:
        retry_after = max(1, int(blocked_until - now))
        return {"allowed": False, "retry_after": retry_after}
    return {"allowed": True, "retry_after": 0}


def record_failed_login(app: Any, *, username: str | None, remote_addr: str | None) -> dict[str, Any]:
    store = _bucket_store(app)
    now = time.time()
    key = _bucket_key(username, remote_addr)
    max_attempts = max(1, int(app.config.get("LOGIN_MAX_ATTEMPTS") or 5))
    window_seconds = max(30, int(app.config.get("LOGIN_WINDOW_SECONDS") or 300))
    lockout_seconds = max(30, int(app.config.get("LOGIN_LOCKOUT_SECONDS") or 300))
    item = store.get(key)
    if not item or float(item.get("window_started_at") or 0) + window_seconds < now:
        item = {
            "count": 0,
            "window_started_at": now,
            "window_seconds": window_seconds,
            "blocked_until": 0.0,
        }
    item["count"] = int(item.get("count") or 0) + 1
    if int(item["count"]) >= max_attempts:
        item["blocked_until"] = now + lockout_seconds
    store[key] = item
    return {
        "count": int(item["count"]),
        "blocked": float(item.get("blocked_until") or 0) > now,
        "retry_after": max(1, int(float(item.get("blocked_until") or 0) - now)) if float(item.get("blocked_until") or 0) > now else 0,
    }


def clear_login_throttle(app: Any, *, username: str | None, remote_addr: str | None) -> None:
    _bucket_store(app).pop(_bucket_key(username, remote_addr), None)
