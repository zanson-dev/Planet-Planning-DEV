from __future__ import annotations

import time
from typing import Any


def _bucket_store(app: Any) -> dict[str, dict[str, float | int]]:
    store = app.extensions.setdefault("request_throttle", {})
    if not isinstance(store, dict):
        store = {}
        app.extensions["request_throttle"] = store
    return store


def _bucket_key(bucket: str, actor: str | None, remote_addr: str | None) -> str:
    safe_bucket = (bucket or "default").strip().lower()[:120]
    safe_actor = (actor or "anonymous").strip().lower()[:120]
    safe_ip = (remote_addr or "unknown").strip()[:120]
    return f"{safe_bucket}|{safe_ip}|{safe_actor}"


def _prune_bucket(store: dict[str, dict[str, float | int]], now: float) -> None:
    stale_keys = [
        key
        for key, item in store.items()
        if float(item.get("window_started_at") or 0) + float(item.get("window_seconds") or 0) < now
        and float(item.get("blocked_until") or 0) < now
    ]
    for key in stale_keys:
        store.pop(key, None)


def consume_request_throttle(
    app: Any,
    *,
    bucket: str,
    actor: str | None,
    remote_addr: str | None,
    max_attempts: int,
    window_seconds: int,
    lockout_seconds: int,
) -> dict[str, Any]:
    store = _bucket_store(app)
    now = time.time()
    _prune_bucket(store, now)
    key = _bucket_key(bucket, actor, remote_addr)
    item = store.get(key)
    if not item or float(item.get("window_started_at") or 0) + window_seconds < now:
        item = {
            "count": 0,
            "window_started_at": now,
            "window_seconds": window_seconds,
            "blocked_until": 0.0,
        }

    blocked_until = float(item.get("blocked_until") or 0)
    if blocked_until > now:
        return {"allowed": False, "retry_after": max(1, int(blocked_until - now))}

    current_count = int(item.get("count") or 0)
    if current_count >= max_attempts:
        item["blocked_until"] = now + lockout_seconds
        store[key] = item
        return {"allowed": False, "retry_after": max(1, int(lockout_seconds))}

    item["count"] = current_count + 1
    store[key] = item
    return {"allowed": True, "retry_after": 0}
