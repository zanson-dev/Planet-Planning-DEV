from __future__ import annotations

from flask import current_app, jsonify, redirect, request, session, url_for

from utils.csrf import validate_csrf
from utils.request_throttle import consume_request_throttle


def actor_user_id() -> int | None:
    user = session.get("user") or {}
    raw = user.get("user_id") or user.get("id")
    try:
        return int(raw) if raw is not None else None
    except (TypeError, ValueError):
        return None


def log_event(*, event_type: str, level: str, status_code: int, message: str, payload: dict | None = None) -> None:
    logger = current_app.extensions.get("app_logger")
    if not logger:
        return
    logger.log_event(
        event_type=event_type,
        level=level,
        actor_user_id=actor_user_id(),
        request_id=None,
        route=request.path,
        method=request.method,
        status_code=status_code,
        duration_ms=None,
        ip=request.remote_addr,
        user_agent=request.headers.get("User-Agent"),
        message=message,
        payload=payload or {},
    )


def log_csrf_rejected(scope: str) -> None:
    log_event(
        event_type="security.csrf_rejected",
        level="warning",
        status_code=400,
        message="invalid_csrf_token",
        payload={"scope": scope},
    )


def log_admin_mutation(action: str, details: dict | None = None) -> None:
    log_event(
        event_type="admin.mutation",
        level="info",
        status_code=200,
        message=action,
        payload=details or {},
    )


def check_admin_throttle(bucket: str, fallback_endpoint: str):
    user = session.get("user") or {}
    actor = str(user.get("username") or user.get("user_id") or user.get("id") or "anonymous")
    outcome = consume_request_throttle(
        current_app,
        bucket=bucket,
        actor=actor,
        remote_addr=request.remote_addr,
        max_attempts=int(current_app.config.get("REQUEST_THROTTLE_MAX_ATTEMPTS") or 10),
        window_seconds=int(current_app.config.get("REQUEST_THROTTLE_WINDOW_SECONDS") or 60),
        lockout_seconds=int(current_app.config.get("REQUEST_THROTTLE_LOCKOUT_SECONDS") or 120),
    )
    if outcome["allowed"]:
        return None
    log_event(
        event_type="security.request_throttled",
        level="warning",
        status_code=429,
        message="rate_limit_exceeded",
        payload={"bucket": bucket, "retry_after": outcome["retry_after"]},
    )
    if request.headers.get("X-Requested-With") == "fetch":
        response = jsonify({"status": "error", "message": "rate limit exceeded"})
        response.status_code = 429
        response.headers["Retry-After"] = str(outcome["retry_after"])
        return response
    return redirect(url_for(fallback_endpoint))


def csrf_error():
    return jsonify({"status": "error", "message": "invalid csrf token"}), 400


def validate_any_csrf(fallback_endpoint: str):
    if validate_csrf():
        return None
    log_csrf_rejected(fallback_endpoint)
    if request.headers.get("X-Requested-With") == "fetch":
        return csrf_error()
    return redirect(url_for(fallback_endpoint))
