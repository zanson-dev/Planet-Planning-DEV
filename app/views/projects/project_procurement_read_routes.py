from __future__ import annotations

from flask import redirect, render_template, url_for

from utils.auth import login_required
from views.projects import project_views as base


@base.project_bp.route("/<int:pid>/procurement")
@login_required
def view_project_procurement(pid):
    base._ensure_project_scope(pid, gate="projects.procurement.view")
    bundle = base._query_service().get_project_procurement_bundle(pid)
    if not bundle:
        return redirect(url_for("project.list_projects"))
    return render_template(
        "views/project_procurement.html",
        project=bundle["project"],
        procurement_items=bundle["procurement_items"],
        purchase_orders=bundle["purchase_orders"],
        subcontractors=bundle["subcontractors"],
        change_orders=bundle["change_orders"],
        supplier_signals=bundle["supplier_signals"],
        summary=bundle["summary"],
    )
