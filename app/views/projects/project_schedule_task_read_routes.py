from __future__ import annotations

from flask import jsonify

from views.projects import project_views as base


@base.project_bp.route("/<int:pid>/schedule/tasks", methods=["GET"])
@base.login_required
def project_schedule_tasks(pid):
    base._ensure_project_scope(pid, gate="projects.schedule.tasks.view")
    project = base.svc().get_project(pid)
    if not project:
        return jsonify({"status": "error", "message": "Project not found"}), 404
    tasks = base.svc().get_tasks(pid)
    summary = base.svc().get_project_summary(pid)
    return jsonify({"tasks": tasks, "summary": summary})
