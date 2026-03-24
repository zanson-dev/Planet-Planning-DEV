from __future__ import annotations

from flask import redirect, render_template, url_for

from views.projects import project_views as base


@base.project_bp.route("/<int:pid>/cost-estimate")
@base.login_required
def view_project_cost_estimate(pid):
    base._ensure_project_scope(pid, gate="projects.cost_estimate.view")
    bundle = base._query_service().get_project_cost_estimate_bundle(pid)
    if not bundle:
        return redirect(url_for("project.list_projects"))
    return render_template(
        "views/project_cost_estimate.html",
        project=bundle["project"],
        cost_estimate=bundle["cost_estimate"],
        categories=bundle["categories"],
        cost_cats_by_budget=bundle["cost_cats_by_budget"],
        items_by_costcat=bundle["items_by_costcat"],
        summary=bundle["summary"],
        budget_totals_by_cat=bundle["budget_totals_by_cat"],
        budget_total_sum=bundle["budget_total_sum"],
        default_allocs=bundle["default_allocs"],
        accounts=bundle["accounts"],
    )
