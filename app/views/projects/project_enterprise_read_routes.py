from __future__ import annotations

from flask import redirect, render_template, url_for

from utils.auth import login_required
from views.projects import project_views as base


@base.project_bp.route("/<int:pid>/resources")
@login_required
def view_project_resources(pid):
    base._ensure_project_scope(pid, gate="projects.resources.view")
    bundle = base._query_service().get_project_resources_bundle(pid)
    if not bundle:
        return redirect(url_for("project.list_projects"))
    return render_template(
        "views/project_resources.html",
        project=bundle["project"],
        staffing=bundle["staffing"],
        machines=bundle["machines"],
        materials=bundle["materials"],
        resource_requests=bundle["resource_requests"],
        supplier_signals=bundle["supplier_signals"],
        summary=bundle["summary"],
    )


@base.project_bp.route("/<int:pid>/production")
@login_required
def view_project_production(pid):
    base._ensure_project_scope(pid, gate="projects.production.view")
    bundle = base._query_service().get_project_production_bundle(pid)
    if not bundle:
        return redirect(url_for("project.list_projects"))
    return render_template(
        "views/project_production.html",
        project=bundle["project"],
        site_reports=bundle["site_reports"],
        checklists=bundle["checklists"],
        supplier_signals=bundle["supplier_signals"],
        workstreams=bundle["workstreams"],
        mobile_handoff=bundle["mobile_handoff"],
        summary=bundle["summary"],
    )


@base.project_bp.route("/<int:pid>/risks")
@login_required
def view_project_risks(pid):
    base._ensure_project_scope(pid, gate="projects.risks.view")
    bundle = base._query_service().get_project_risks_bundle(pid)
    if not bundle:
        return redirect(url_for("project.list_projects"))
    return render_template(
        "views/project_risks.html",
        project=bundle["project"],
        risks=bundle["risks"],
        signals=bundle["signals"],
        summary=bundle["summary"],
    )


@base.project_bp.route("/<int:pid>/quality")
@login_required
def view_project_quality(pid):
    base._ensure_project_scope(pid, gate="projects.quality.view")
    bundle = base._query_service().get_project_quality_bundle(pid)
    if not bundle:
        return redirect(url_for("project.list_projects"))
    return render_template(
        "views/project_quality.html",
        project=bundle["project"],
        issues=bundle["issues"],
        deviations=bundle["deviations"],
        safety_notes=bundle["safety_notes"],
        production_checklists=bundle["production_checklists"],
        quality_observations=bundle["quality_observations"],
        supplier_signals=bundle["supplier_signals"],
        summary=bundle["summary"],
    )


@base.project_bp.route("/<int:pid>/reporting")
@login_required
def view_project_reporting(pid):
    base._ensure_project_scope(pid, gate="projects.reporting.view")
    bundle = base._query_service().get_project_reporting_bundle(pid)
    if not bundle:
        return redirect(url_for("project.list_projects"))
    return render_template(
        "views/project_reporting.html",
        project=bundle["project"],
        kpis=bundle["kpis"],
        pending_approvals=bundle["pending_approvals"],
        readiness=bundle["readiness"],
        mobile_handoff=bundle["mobile_handoff"],
        reporting_signals=bundle["reporting_signals"],
        recent_activity=bundle["recent_activity"],
        history=bundle["history"],
    )
