from __future__ import annotations

from flask import redirect, render_template, url_for

from utils.auth import login_required
from views.projects import project_views as base


@base.project_bp.route("/<int:pid>/structure")
@login_required
def view_project_structure(pid):
    base._ensure_project_scope(pid, gate="projects.structure.view")
    bundle = base._query_service().get_project_structure_bundle(pid)
    if not bundle:
        return redirect(url_for("project.list_projects"))
    return render_template(
        "views/project_structure.html",
        project=bundle["project"],
        corporate_context=bundle["corporate_context"],
        command_structure=bundle["command_structure"],
        command_signals=bundle["command_signals"],
        command_overrides=bundle["command_overrides"],
        lifecycle=bundle["lifecycle"],
        lifecycle_events=bundle["lifecycle_events"],
        lifecycle_stage_overrides=bundle["lifecycle_stage_overrides"],
        wbs_preview=bundle["wbs_preview"],
        contracts=bundle["contracts"],
        summary=bundle["summary"],
    )


@base.project_bp.route("/<int:pid>/corporate")
@login_required
def view_project_corporate(pid):
    base._ensure_project_scope(pid, gate="projects.corporate.view")
    bundle = base._query_service().get_project_corporate_bundle(pid)
    if not bundle:
        return redirect(url_for("project.list_projects"))
    return render_template(
        "views/project_corporate.html",
        project=bundle["project"],
        corporate_context=bundle["corporate_context"],
        hierarchy=bundle["hierarchy"],
        portfolio_links=bundle["portfolio_links"],
        related_contracts=bundle["related_contracts"],
        corporate_signals=bundle["corporate_signals"],
        summary=bundle["summary"],
    )


@base.project_bp.route("/<int:pid>/wbs")
@login_required
def view_project_wbs(pid):
    base._ensure_project_scope(pid, gate="projects.wbs.view")
    bundle = base._query_service().get_project_wbs_bundle(pid)
    if not bundle:
        return redirect(url_for("project.list_projects"))
    return render_template(
        "views/project_wbs.html",
        project=bundle["project"],
        rows=bundle["rows"],
        wbs_entries=bundle["wbs_entries"],
        summary=bundle["summary"],
    )


@base.project_bp.route("/<int:pid>/contract")
@login_required
def view_project_contract(pid):
    base._ensure_project_scope(pid, gate="projects.contract.view")
    bundle = base._query_service().get_project_contract_bundle(pid)
    if not bundle:
        return redirect(url_for("project.list_projects"))
    return render_template(
        "views/project_contract.html",
        project=bundle["project"],
        corporate_context=bundle["corporate_context"],
        contracts=bundle["contracts"],
        governance=bundle["governance"],
        contract_decisions=bundle["contract_decisions"],
        contract_summary=bundle["contract_summary"],
    )
