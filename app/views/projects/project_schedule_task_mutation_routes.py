from __future__ import annotations

from flask import jsonify, request

from utils.csrf import validate_csrf
from views.projects import project_views as base


def _ensure_scope_for_task(task_id: int, *, gate: str) -> None:
    pid = base._project_id_for_task(task_id)
    if pid is not None:
        base._ensure_project_scope(pid, gate=gate)


@base.project_bp.route("/<int:pid>/schedule/tasks", methods=["POST"])
@base.login_required
def create_project_schedule_task(pid):
    base._ensure_admin_or_manager()
    base._ensure_project_scope(pid, gate="projects.schedule.tasks.create")
    project = base.svc().get_project(pid)
    if not project:
        return jsonify({"status": "error", "message": "Project not found"}), 404
    if not validate_csrf():
        return base._csrf_json_error()
    data = request.get_json() or {}
    try:
        payload, status_code = base._mutation_service().create_schedule_task(pid, data)
    except ValueError as exc:
        return jsonify({"status": "error", "message": str(exc)}), 400
    return jsonify(payload), status_code


@base.project_bp.route("/schedule/tasks/<int:task_id>", methods=["PUT", "DELETE"])
@base.login_required
def project_schedule_task_detail(task_id):
    base._ensure_admin_or_manager()
    _ensure_scope_for_task(
        task_id,
        gate=("projects.schedule.tasks.delete" if request.method == "DELETE" else "projects.schedule.tasks.update"),
    )
    if not validate_csrf():
        return base._csrf_json_error()
    if request.method == "DELETE":
        try:
            return jsonify(base._mutation_service().delete_schedule_task(task_id))
        except LookupError:
            return jsonify({"status": "error", "message": "Task not found"}), 404

    data = request.get_json() or {}
    try:
        payload = base._mutation_service().update_schedule_task(task_id, data)
    except LookupError:
        return jsonify({"status": "error", "message": "Task not found"}), 404
    except ValueError as exc:
        return jsonify({"status": "error", "message": str(exc)}), 400
    return jsonify(payload)


@base.project_bp.route("/schedule/tasks/<int:task_id>/dates", methods=["POST"])
@base.login_required
def project_schedule_task_dates(task_id):
    base._ensure_admin_or_manager()
    _ensure_scope_for_task(task_id, gate="projects.schedule.tasks.dates")
    if not validate_csrf():
        return base._csrf_json_error()
    data = request.get_json() or {}
    try:
        task = base.svc().update_task(task_id, data)
    except LookupError:
        return jsonify({"status": "error", "message": "Task not found"}), 404
    except ValueError as exc:
        return jsonify({"status": "error", "message": str(exc)}), 400
    return jsonify({"status": "success", "task": task})


@base.project_bp.route("/<int:pid>/schedule/reorder", methods=["POST"])
@base.login_required
def project_schedule_reorder(pid):
    base._ensure_admin_or_manager()
    base._ensure_project_scope(pid, gate="projects.schedule.reorder")
    if not validate_csrf():
        return base._csrf_json_error()
    project = base.svc().get_project(pid)
    if not project:
        return jsonify({"status": "error", "message": "Project not found"}), 404

    data = request.get_json() or {}
    order = data.get("order") or []
    try:
        return jsonify(base._mutation_service().reorder_schedule_tasks(pid, order))
    except Exception as exc:
        return jsonify({"status": "error", "message": str(exc)}), 400
