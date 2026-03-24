from __future__ import annotations

from flask import redirect, render_template, url_for

from utils.auth import login_required
from views.projects import project_views as base


@base.project_bp.route("/<int:pid>/schedule")
@login_required
def view_project_schedule(pid):
    base._ensure_project_scope(pid, gate="projects.schedule.view")
    bundle = base._query_service().get_project_schedule_bundle(pid)
    if not bundle:
        return redirect(url_for("project.list_projects"))
    return render_template(
        "views/project_gantt.html",
        project=bundle["project"],
        tasks=bundle["tasks"],
        summary=bundle["summary"],
        wbs_rows=bundle["wbs_rows"],
        wbs_summary=bundle["wbs_summary"],
        document_readiness=bundle["document_readiness"],
        release_rows=bundle["release_rows"],
        schedule_signals=bundle["schedule_signals"],
        supplier_signals=bundle["supplier_signals"],
    )
