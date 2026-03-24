from __future__ import annotations

import json
from datetime import datetime, timedelta

from flask import Blueprint, Response, abort, current_app, g, jsonify, render_template, request

from ..models.audit_log import AuditLogStore
from ..models.event_log import EventLogStore
from ..services.event_collector import normalize_ui_event
from ..services.sanitizer import sanitize
from scaffold.permissions import user_roles
from utils.auth import login_required
from utils.request_throttle import consume_request_throttle


def _ensure_admin():
    if "ADMIN" not in user_roles():
        abort(403)


def _user_id() -> int | None:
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


def _app_logger():
    try:
        return current_app.extensions.get("app_logger")
    except Exception:
        return None


def _check_export_throttle(bucket: str) -> Response | None:
    user = None
    try:
        from flask import session

        user = session.get("user") or {}
    except Exception:
        user = {}
    actor = str((user or {}).get("username") or _user_id() or "anonymous")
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
    logger = _app_logger()
    if logger:
        logger.log_event(
            event_type="security.request_throttled",
            level="warning",
            actor_user_id=_user_id(),
            request_id=getattr(request, "request_id", None) or request.headers.get("X-Request-Id"),
            route=request.path,
            method=request.method,
            status_code=429,
            duration_ms=None,
            ip=request.remote_addr,
            user_agent=request.headers.get("User-Agent"),
            message="rate_limit_exceeded",
            payload={"bucket": bucket, "retry_after": outcome["retry_after"]},
        )
    return Response("rate limit exceeded", status=429, headers={"Retry-After": str(outcome["retry_after"])})


def get_blueprint() -> Blueprint:
    bp = Blueprint(
        "logs",
        __name__,
        url_prefix="",
        template_folder="../templates",
        static_folder="../ui",
        static_url_path="/static/logging",
    )

    @bp.post("/api/log/ui")
    @login_required
    def ui_log():
        if not current_app.config.get("LOGGING_ENABLED", True):
            return jsonify({"status": "disabled"})
        if not current_app.config.get("UI_EVENT_LOGGING_ENABLED", True):
            return jsonify({"status": "disabled"})

        data = request.get_json(silent=True) or {}
        events = data.get("events")
        if isinstance(events, dict):
            events = [events]
        if not isinstance(events, list):
            events = [data] if isinstance(data, dict) else []

        logger = current_app.extensions.get("app_logger")
        if not logger:
            return jsonify({"status": "ok"})

        for ev in events[:50]:
            if not isinstance(ev, dict):
                continue
            normalized = normalize_ui_event(ev)
            logger.log_event(
                event_type="ui_event",
                level="info",
                actor_user_id=_user_id(),
                request_id=getattr(request, "request_id", None) or request.headers.get("X-Request-Id"),
                route=normalized.get("route") or request.path,
                method="UI",
                status_code=None,
                duration_ms=None,
                ip=request.remote_addr,
                user_agent=request.headers.get("User-Agent"),
                message=None,
                payload=normalized,
            )

        return jsonify({"status": "ok"})

    @bp.get("/logs")
    @login_required
    def logs_index():
        _ensure_admin()
        kind = (request.args.get("kind") or "event").strip().lower()
        event_type = (request.args.get("event_type") or "").strip() or None
        level = (request.args.get("level") or "").strip() or None
        actor_user_id = request.args.get("user_id", type=int)
        entity_type = (request.args.get("entity_type") or "").strip() or None
        entity_id = (request.args.get("entity_id") or "").strip() or None
        action = (request.args.get("action") or "").strip() or None

        since = (request.args.get("since") or "").strip() or None
        until = (request.args.get("until") or "").strip() or None
        if not since:
            since = (datetime.utcnow() - timedelta(days=7)).replace(microsecond=0).isoformat()

        limit = min(500, max(20, request.args.get("limit", type=int) or 200))

        rows = []
        error = None
        try:
            if kind == "audit":
                rows = AuditLogStore(g.db).list(
                    limit=limit,
                    offset=0,
                    actor_user_id=actor_user_id,
                    entity_type=entity_type,
                    entity_id=entity_id,
                    action=action,
                    since_iso=since,
                    until_iso=until,
                )
            else:
                kind = "event"
                rows = EventLogStore(g.db).list(
                    limit=limit,
                    offset=0,
                    event_type=event_type,
                    level=level,
                    actor_user_id=actor_user_id,
                    since_iso=since,
                    until_iso=until,
                )
        except Exception as exc:
            rows = []
            error = str(exc)
        is_partial = request.args.get("partial") == "1"
        template_name = "logs/_table.html" if is_partial else "logs/index.html"
        return render_template(template_name, kind=kind, rows=rows, q=request.args, error=error)

    @bp.get("/logs/event/<int:event_id>")
    @login_required
    def event_detail(event_id: int):
        _ensure_admin()
        error = None
        try:
            row = EventLogStore(g.db).get(event_id)
        except Exception as exc:
            row = None
            error = str(exc)
        if not row and not error:
            abort(404)
        return render_template("logs/detail.html", kind="event", row=row or {}, error=error)

    @bp.get("/logs/audit/<int:audit_id>")
    @login_required
    def audit_detail(audit_id: int):
        _ensure_admin()
        error = None
        try:
            row = AuditLogStore(g.db).get(audit_id)
        except Exception as exc:
            row = None
            error = str(exc)
        if not row and not error:
            abort(404)
        return render_template("logs/detail.html", kind="audit", row=row or {}, error=error)

    @bp.get("/logs/export")
    @login_required
    def logs_export():
        _ensure_admin()
        throttled = _check_export_throttle("logs.export")
        if throttled:
            return throttled
        kind = (request.args.get("kind") or "event").strip().lower()
        fmt = (request.args.get("format") or "json").strip().lower()
        limit = min(2000, max(1, request.args.get("limit", type=int) or 500))
        if kind == "audit":
            rows = AuditLogStore(g.db).list(limit=limit)
        else:
            rows = EventLogStore(g.db).list(limit=limit)
        rows = sanitize(rows, allow_pii=False)
        if fmt == "csv":
            import csv
            from io import StringIO

            buf = StringIO()
            if kind == "audit":
                fieldnames = [
                    "audit_id",
                    "created_at",
                    "actor_user_id",
                    "action",
                    "entity_type",
                    "entity_id",
                    "route",
                    "method",
                ]
            else:
                fieldnames = [
                    "event_id",
                    "created_at",
                    "actor_user_id",
                    "event_type",
                    "level",
                    "route",
                    "method",
                    "status_code",
                    "duration_ms",
                ]
            writer = csv.DictWriter(buf, fieldnames=fieldnames)
            writer.writeheader()
            for row in rows:
                writer.writerow({k: row.get(k, "") for k in fieldnames})
            return current_app.response_class(buf.getvalue(), mimetype="text/csv")

        return current_app.response_class(
            json.dumps({"kind": kind, "rows": rows}, ensure_ascii=False),
            mimetype="application/json",
        )

    return bp
