from __future__ import annotations

from flask import redirect, request, url_for

from utils.auth import login_required
from utils.csrf import validate_csrf
from views.projects import project_views as base


@base.project_bp.route("/<int:pid>/invoice-approvers", methods=["POST"])
@login_required
def set_invoice_approvers(pid: int):
    base._ensure_admin_or_manager()
    base._ensure_project_scope(pid, gate="projects.invoice_approvers.update")
    if not validate_csrf():
        return "invalid csrf token", 400

    def _int_or_none(key: str) -> int | None:
        raw = (request.form.get(key) or "").strip()
        if not raw:
            return None
        try:
            return int(raw)
        except Exception:
            return None

    team_leader_user_id = _int_or_none("team_leader_user_id")
    project_manager_user_id = _int_or_none("project_manager_user_id")

    base._mutation_service().set_invoice_approvers(
        pid,
        team_leader_user_id=team_leader_user_id,
        project_manager_user_id=project_manager_user_id,
    )

    return redirect(url_for("project.view_project_details", pid=pid))
