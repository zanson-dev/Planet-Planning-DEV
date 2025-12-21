from __future__ import annotations

import traceback

from flask import got_request_exception, request

from ..services.sanitizer import sanitize


def _get_actor_user_id() -> int | None:
    try:
        from flask import session

        user = session.get("user") or {}
    except Exception:
        user = {}
    uid = user.get("user_id") or user.get("id")
    try:
        return int(uid)
    except Exception:
        return None


def _ip() -> str | None:
    try:
        return request.headers.get("X-Forwarded-For", "").split(",")[0].strip() or request.remote_addr
    except Exception:
        return None


def _ua() -> str | None:
    try:
        return request.headers.get("User-Agent")
    except Exception:
        return None


def init_response_logger(app, logger):
    if not logger:
        return

    @got_request_exception.connect_via(app)
    def _on_exception(sender, exception, **extra):
        try:
            tb = traceback.format_exc(limit=20)
        except Exception:
            tb = None
        try:
            logger.log_event(
                event_type="exception",
                level="error",
                actor_user_id=_get_actor_user_id(),
                request_id=getattr(request, "request_id", None),
                route=request.path,
                method=request.method,
                status_code=None,
                duration_ms=None,
                ip=_ip(),
                user_agent=_ua(),
                message=str(exception),
                payload={"exception_type": type(exception).__name__, "traceback": tb},
            )
        except Exception:
            return

    @app.after_request
    def _log_response(resp):
        if not logger.enabled:
            return resp
        p = request.path or ""
        if p.startswith("/static/") or p.startswith("/favicon"):
            return resp
        if p.startswith("/api/log/"):
            return resp

        start = getattr(request, "_start_time", None)
        duration_ms = None
        if start is not None:
            try:
                duration_ms = int((__import__("time").perf_counter() - start) * 1000)
            except Exception:
                duration_ms = None

        actor_user_id = _get_actor_user_id()
        status_code = getattr(resp, "status_code", None)

        is_api = p.startswith("/api/") or (request.headers.get("X-Requested-With") == "fetch")
        is_mutation = request.method in {"POST", "PUT", "PATCH", "DELETE"}
        security_status = status_code in {401, 403, 429}
        should_log = is_api or is_mutation or security_status or (status_code or 0) >= 500
        if not should_log:
            return resp

        payload = {
            "query_keys": sorted(list((request.args or {}).keys()))[:50],
            "content_type": request.headers.get("Content-Type"),
            "content_length": request.content_length,
        }
        if is_mutation and request.is_json:
            try:
                payload["json_keys"] = sorted(list((request.get_json(silent=True) or {}).keys()))[:50]
            except Exception:
                pass

        logger.log_event(
            event_type="api_request" if is_api else "request",
            level="warning" if security_status else ("error" if (status_code or 0) >= 500 else "info"),
            actor_user_id=actor_user_id,
            request_id=getattr(request, "request_id", None),
            route=p,
            method=request.method,
            status_code=status_code,
            duration_ms=duration_ms,
            ip=_ip(),
            user_agent=_ua(),
            message=None,
            payload=sanitize(payload, allow_pii=False),
        )
        return resp

