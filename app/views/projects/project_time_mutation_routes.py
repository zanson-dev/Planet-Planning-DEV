from __future__ import annotations

from flask import jsonify, request, session

from utils.csrf import validate_csrf
from views.projects import project_views as base


def _ensure_scope_for_time_entry(entry_id: int, *, gate: str) -> None:
    pid = base._project_id_for_time_entry(entry_id)
    if pid is not None:
        base._ensure_project_scope(pid, gate=gate)


@base.project_bp.route("/<int:pid>/time-entries", methods=["POST"])
@base.login_required
def create_project_time_entry(pid):
    base._ensure_project_scope(pid, gate="projects.time.entries")
    project = base.svc().get_project(pid)
    if not project:
        return jsonify({"status": "error", "message": "Project not found"}), 404
    if not validate_csrf():
        return base._csrf_json_error()
    payload, status_code = base._mutation_service().create_project_time_entry(pid, request.get_json() or {}, session.get("user"))
    return jsonify(payload), status_code


@base.project_bp.route("/time-entries/<int:entry_id>", methods=["PUT", "DELETE"])
@base.time_bp.route("/time-entries/<int:entry_id>", methods=["PUT", "DELETE"])
@base.login_required
def time_entry_detail(entry_id):
    _ensure_scope_for_time_entry(
        entry_id,
        gate=("projects.time.entry.delete" if request.method == "DELETE" else "projects.time.entry.update"),
    )
    if not validate_csrf():
        return base._csrf_json_error()
    if request.method == "DELETE":
        payload, status_code = base._mutation_service().delete_time_entry(entry_id)
        return jsonify(payload), status_code

    payload, status_code = base._mutation_service().update_time_entry(entry_id, request.get_json() or {})
    return jsonify(payload), status_code


@base.project_bp.route("/time-entries", methods=["POST"])
@base.time_bp.route("/time-entries", methods=["POST"])
@base.login_required
def create_time_entry_global():
    data = request.get_json() or {}
    if not validate_csrf():
        return base._csrf_json_error()
    try:
        pid = int(data.get("project_id"))
    except (TypeError, ValueError):
        return jsonify({"status": "error", "message": "Project is required"}), 400
    base._ensure_project_scope(pid, gate="projects.time.entries.global_create")
    try:
        entry = base.svc().create_time_entry(pid, data, session.get("user"))
    except ValueError as exc:
        return jsonify({"status": "error", "message": str(exc)}), 400
    return jsonify({"status": "success", "entry": entry}), 201
