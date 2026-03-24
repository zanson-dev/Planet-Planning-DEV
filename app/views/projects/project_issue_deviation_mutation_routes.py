from __future__ import annotations

from flask import jsonify, request, session

from utils.csrf import validate_csrf
from views.projects import project_views as base


@base.project_bp.route("/<int:pid>/issues/data", methods=["POST"])
@base.login_required
def create_issue(pid):
    base._ensure_project_scope(pid, gate="projects.issues.create")
    if not validate_csrf():
        return base._csrf_json_error()
    payload, status_code = base._mutation_service().create_issue(pid, request.get_json() or {}, session.get("user"))
    return jsonify(payload), status_code


@base.project_bp.route("/<int:pid>/deviations/data", methods=["POST"])
@base.login_required
def create_deviation(pid):
    base._ensure_project_scope(pid, gate="projects.deviations.create")
    if not validate_csrf():
        return base._csrf_json_error()
    payload, status_code = base._mutation_service().create_deviation(pid, request.get_json() or {}, session.get("user"))
    return jsonify(payload), status_code


@base.project_bp.route("/<int:pid>/issues/<int:issue_id>", methods=["DELETE"])
@base.login_required
def delete_issue(pid, issue_id):
    base._ensure_project_scope(pid, gate="projects.issues.delete")
    if not validate_csrf():
        return base._csrf_json_error()
    payload, status_code = base._mutation_service().delete_issue(pid, issue_id)
    return jsonify(payload), status_code


@base.project_bp.route("/<int:pid>/deviation/toggle", methods=["POST"])
@base.login_required
def toggle_deviation(pid):
    base._ensure_project_scope(pid, gate="projects.deviation.toggle")
    if not validate_csrf():
        return jsonify({"status": "error", "message": "invalid csrf token"}), 400
    payload, status_code = base._mutation_service().toggle_deviation(pid)
    return jsonify(payload), status_code


@base.project_bp.route("/<int:pid>/deviations/<int:deviation_id>", methods=["DELETE"])
@base.login_required
def delete_deviation(pid, deviation_id):
    base._ensure_project_scope(pid, gate="projects.deviations.delete")
    if not validate_csrf():
        return base._csrf_json_error()
    payload, status_code = base._mutation_service().delete_deviation(pid, deviation_id)
    return jsonify(payload), status_code


@base.project_bp.route("/<int:pid>/deviations/<int:deviation_id>/notes", methods=["POST"])
@base.login_required
def create_deviation_note(pid, deviation_id):
    base._ensure_project_scope(pid, gate="projects.deviation.note.create")
    if not validate_csrf():
        return base._csrf_json_error()
    payload, status_code = base._mutation_service().create_deviation_note(
        pid,
        deviation_id,
        request.get_json() or {},
        session.get("user"),
    )
    return jsonify(payload), status_code


@base.project_bp.route("/<int:pid>/deviations/<int:deviation_id>/notes/<int:note_id>", methods=["DELETE"])
@base.login_required
def delete_deviation_note(pid, deviation_id, note_id):
    base._ensure_project_scope(pid, gate="projects.deviation.note.delete")
    if not validate_csrf():
        return base._csrf_json_error()
    payload, status_code = base._mutation_service().delete_deviation_note(deviation_id, note_id)
    return jsonify(payload), status_code
