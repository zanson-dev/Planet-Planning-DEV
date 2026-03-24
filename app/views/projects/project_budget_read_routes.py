from __future__ import annotations

from flask import redirect, render_template, url_for

from views.projects import project_views as base


@base.project_bp.route("/<int:pid>/budget")
@base.login_required
def view_project_budget(pid):
    base._ensure_project_scope(pid, gate="projects.budget.view")
    bundle = base._query_service().get_project_budget_bundle(pid)
    if not bundle:
        return redirect(url_for("project.list_projects"))
    return render_template(
        "views/project_budget.html",
        project=bundle["project"],
        budget=bundle["budget"],
        items=bundle["items"],
        summary=bundle["summary"],
        categories=bundle["categories"],
        items_by_cat=bundle["items_by_cat"],
        budget_totals_by_cat=bundle["budget_totals_by_cat"],
    )
