from __future__ import annotations

from flask import redirect, render_template, url_for

from utils.auth import login_required
from views.projects import project_views as base


@base.project_bp.route("/<int:pid>/documents")
@login_required
def view_project_documents(pid):
    base._ensure_project_scope(pid, gate="projects.documents.view")
    bundle = base._query_service().get_project_documents_bundle(pid)
    if not bundle:
        return redirect(url_for("project.list_projects"))
    return render_template(
        "views/project_documents.html",
        project=bundle["project"],
        documents=bundle["documents"],
        drawings=bundle["drawings"],
        models=bundle["models"],
        workdocs=bundle["workdocs"],
        summary=bundle["summary"],
        revision_log=bundle["revision_log"],
        approvals=bundle["approvals"],
        linked_flows=bundle["linked_flows"],
    )
