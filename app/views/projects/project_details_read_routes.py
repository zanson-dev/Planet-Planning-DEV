from __future__ import annotations

from flask import redirect, render_template, url_for

from scaffold.permissions import user_roles
from utils.auth import login_required
from views.projects import project_views as base


@base.project_bp.route("/<int:pid>/details")
@login_required
def view_project_details(pid):
    base._ensure_project_scope(pid, gate="projects.details.view")
    roles = user_roles()
    can_edit_invoice_approvers = "ADMIN" in roles or "MANAGER" in roles
    bundle = base._query_service().get_project_details_bundle(
        pid,
        include_invoice_controls=can_edit_invoice_approvers,
    )
    if not bundle:
        return redirect(url_for("project.list_projects"))

    return render_template(
        "views/project_details.html",
        project=bundle["project"],
        issues=bundle["issues"],
        diary_entries=bundle["diary_entries"],
        deviations=bundle["deviations"],
        project_documents=bundle["project_documents"],
        invoice_approvers=bundle["invoice_approvers"],
        users=bundle["users"],
        can_edit_invoice_approvers=can_edit_invoice_approvers,
    )
