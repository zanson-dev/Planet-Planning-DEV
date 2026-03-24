from __future__ import annotations

from flask import redirect, request, url_for

from utils.auth import login_required
from utils.csrf import validate_csrf
from views.projects import project_views as base


@base.project_bp.route("/<int:pid>/schedule", methods=["POST"])
@login_required
def create_project_schedule_signal(pid):
    base._ensure_admin_or_manager()
    base._ensure_project_scope(pid, gate="projects.schedule.create")
    if not validate_csrf():
        return "invalid csrf token", 400
    base._mutation_service().create_project_schedule_signal(pid, request.form)
    return redirect(url_for("project.view_project_schedule", pid=pid))
