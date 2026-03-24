"""PPP API blueprint registration."""

from __future__ import annotations

import json
import re
from typing import Any

from flask import Blueprint, jsonify, request, session, g

from .agent import PPPAgent
from .permissions import command_requires_project_scope, normalize_command
from dao.cache_dao import CacheDAO
from utils.csrf import validate_csrf
from utils.decorators import log_scope_denied
from views.projects import project_views as project_base


_LEGACY_PROJECT_ROUTE_RE = re.compile(r"/project/(?P<pid>\d+)(?:/|$)", re.IGNORECASE)
_ACTIVE_PROJECT_ROUTE_RE = re.compile(r"/projects/active/(?P<pid>\d+)(?:/|$)", re.IGNORECASE)


def _as_int(value: Any) -> int | None:
    try:
        return int(value) if value is not None else None
    except Exception:
        return None


def _resolve_project_id(*, page: Any, ui_context: Any) -> int | None:
    if isinstance(ui_context, dict):
        for key in ("project_id", "projectId"):
            parsed = _as_int(ui_context.get(key))
            if parsed is not None:
                return parsed
    page_text = str(page or "").strip()
    if page_text:
        for pattern in (_ACTIVE_PROJECT_ROUTE_RE, _LEGACY_PROJECT_ROUTE_RE):
            match = pattern.search(page_text)
            if match:
                parsed = _as_int(match.group("pid"))
                if parsed is not None:
                    return parsed
    return None


def _enforce_project_scope(
    *,
    command: str | None,
    page: Any,
    ui_context: dict[str, Any] | None,
    gate: str,
) -> tuple[tuple[Any, int] | None, int | None]:
    pid = _resolve_project_id(page=page, ui_context=ui_context)
    if command_requires_project_scope(command) and pid is None:
        return (
            jsonify(
                {
                    "error": "project_scope_required",
                    "message": "project_id is required for project-bound PPP commands.",
                }
            ),
            400,
        ), None
    if pid is None:
        return None, None
    project = project_base.svc().get_project(pid)
    if not project:
        return (jsonify({"error": "not_found", "message": "Project not found"}), 404), None
    if not project_base._can_access_project(pid):
        log_scope_denied(gate=gate, resource="project", resource_id=int(pid))
        return (jsonify({"error": "forbidden", "message": "project scope denied"}), 403), None
    return None, int(pid)


def get_blueprint() -> Blueprint:
    """Return the PPP API blueprint."""
    ppp_bp = Blueprint("ppp", __name__, url_prefix="/api/ppp")

    @ppp_bp.post("/message")
    def ppp_message() -> Any:
        if not validate_csrf():
            return jsonify({"error": "invalid csrf token"}), 400
        payload = request.get_json(silent=True) or {}
        message = str(payload.get("message") or "").strip()
        command = payload.get("command")
        normalized_command = normalize_command(command)
        confirmed = bool(payload.get("confirm"))
        page = payload.get("page")
        ui_context = payload.get("ui_context")
        if not isinstance(ui_context, dict):
            ui_context = {}
        selected_task_ids = payload.get("selected_task_ids") or []
        if not message and not command:
            return jsonify({"error": "Message or command required."}), 400
        scope_error, scoped_project_id = _enforce_project_scope(
            command=normalized_command,
            page=page,
            ui_context=ui_context,
            gate=(f"ppp.command.{normalized_command}" if normalized_command else "ppp.message.scope"),
        )
        if scope_error is not None:
            return scope_error
        if scoped_project_id is not None:
            ui_context["project_id"] = scoped_project_id

        user = session.get("user") or {}
        roles = session.get("roles") or []
        permissions = user.get("permissions") or []
        if isinstance(permissions, str):
            try:
                permissions = json.loads(permissions)
            except Exception:
                permissions = []
        agent = PPPAgent(
            db=getattr(g, "db", None),
            user=user,
            roles=roles,
            permissions=permissions,
        )
        response = agent.handle_message(
            message=message,
            page=page,
            ui_context=ui_context,
            command=command,
            confirmed=confirmed,
            selected_task_ids=selected_task_ids,
        )
        return jsonify(response.to_dict())

    @ppp_bp.post("/suggestions")
    def ppp_suggestions() -> Any:
        if not validate_csrf():
            return jsonify({"error": "invalid csrf token"}), 400
        payload = request.get_json(silent=True) or {}
        page = payload.get("page")
        ui_context = payload.get("ui_context")
        if not isinstance(ui_context, dict):
            ui_context = {}
        scope_error, scoped_project_id = _enforce_project_scope(
            command=None,
            page=page,
            ui_context=ui_context,
            gate="ppp.suggestions.scope",
        )
        if scope_error is not None:
            return scope_error
        if scoped_project_id is not None:
            ui_context["project_id"] = scoped_project_id
        selected_task_ids = payload.get("selected_task_ids") or []
        user = session.get("user") or {}
        roles = session.get("roles") or []
        permissions = user.get("permissions") or []
        if isinstance(permissions, str):
            try:
                permissions = json.loads(permissions)
            except Exception:
                permissions = []
        agent = PPPAgent(
            db=getattr(g, "db", None),
            user=user,
            roles=roles,
            permissions=permissions,
        )
        suggestions = agent.handle_suggestions(
            page=page,
            ui_context=ui_context,
            selected_task_ids=selected_task_ids,
        )
        if scoped_project_id is None:
            suggestions = [item for item in suggestions if not command_requires_project_scope(item.get("command"))]
        return jsonify({"suggestions": suggestions})

    @ppp_bp.post("/feedback")
    def ppp_feedback() -> Any:
        if not validate_csrf():
            return jsonify({"error": "invalid csrf token"}), 400
        payload = request.get_json(silent=True) or {}
        kind = payload.get("kind") or "pattern"
        data = payload.get("payload") or {}
        user = session.get("user") or {}
        roles = session.get("roles") or []
        permissions = user.get("permissions") or []
        if isinstance(permissions, str):
            try:
                permissions = json.loads(permissions)
            except Exception:
                permissions = []
        agent = PPPAgent(
            db=getattr(g, "db", None),
            user=user,
            roles=roles,
            permissions=permissions,
        )
        record = agent.record_feedback(kind=kind, payload=data)
        return jsonify({"recorded": record})

    @ppp_bp.get("/repo-workflow")
    def ppp_repo_workflow() -> Any:
        db = getattr(g, "db", None)
        if db is None:
            return jsonify({"event": None})
        event = CacheDAO(db).get("repo_workflow.last_event")
        if not isinstance(event, dict):
            event = None
        return jsonify({"event": event})

    @ppp_bp.get("/status")
    def ppp_status() -> Any:
        user = session.get("user") or {}
        roles = session.get("roles") or []
        permissions = user.get("permissions") or []
        if isinstance(permissions, str):
            try:
                permissions = json.loads(permissions)
            except Exception:
                permissions = []
        agent = PPPAgent(
            db=getattr(g, "db", None),
            user=user,
            roles=roles,
            permissions=permissions,
        )
        return jsonify(agent.describe_status())

    return ppp_bp
