"""PPP API blueprint registration."""

from __future__ import annotations

import json
from typing import Any

from flask import Blueprint, jsonify, request, session, g

from .agent import PPPAgent
from dao.cache_dao import CacheDAO


def get_blueprint() -> Blueprint:
    """Return the PPP API blueprint."""
    ppp_bp = Blueprint("ppp", __name__, url_prefix="/api/ppp")

    @ppp_bp.post("/message")
    def ppp_message() -> Any:
        payload = request.get_json(silent=True) or {}
        message = str(payload.get("message") or "").strip()
        command = payload.get("command")
        confirmed = bool(payload.get("confirm"))
        page = payload.get("page")
        ui_context = payload.get("ui_context") or {}
        if isinstance(ui_context, dict) and "project_id" not in ui_context:
            ui_context["project_id"] = session.get("project_id")
        selected_task_ids = payload.get("selected_task_ids") or []
        if not message and not command:
            return jsonify({"error": "Message or command required."}), 400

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
        payload = request.get_json(silent=True) or {}
        page = payload.get("page")
        ui_context = payload.get("ui_context") or {}
        if isinstance(ui_context, dict) and "project_id" not in ui_context:
            ui_context["project_id"] = session.get("project_id")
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
        return jsonify({"suggestions": suggestions})

    @ppp_bp.post("/feedback")
    def ppp_feedback() -> Any:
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
