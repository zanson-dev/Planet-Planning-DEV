from __future__ import annotations

from flask import current_app, jsonify, request

from utils.auth import login_required
from utils.csrf import validate_csrf
from views.projects import project_views as base


@base.project_bp.route("/create", methods=["POST"])
@login_required
def create_project_ajax():
    base._ensure_admin_or_manager()
    if not validate_csrf():
        return base._csrf_json_error()
    data = request.get_json()
    try:
        start_at = int(current_app.config.get("PROJECT_ACCOUNT_START_AT") or 5000)
    except Exception:
        start_at = 5000
    payload = base._mutation_service().create_project(
        data,
        auto_create_account=bool(current_app.config.get("PROJECT_ACCOUNT_AUTO_CREATE", True)),
        project_account_start_at=start_at,
    )
    return jsonify(payload)


@base.project_bp.route("/<int:pid>/update", methods=["POST"])
@login_required
def update_project_ajax(pid):
    base._ensure_admin_or_manager()
    base._ensure_project_scope(pid, gate="projects.update")
    if not validate_csrf():
        return base._csrf_json_error()
    data = request.get_json()
    return jsonify(base._mutation_service().update_project(pid, data))


@base.project_bp.route("/<int:pid>/delete", methods=["POST"])
@login_required
def delete_project(pid):
    base._ensure_admin_or_manager()
    base._ensure_project_scope(pid, gate="projects.delete")
    if not validate_csrf():
        return base._csrf_json_error()
    return jsonify(base._mutation_service().delete_project(pid))
