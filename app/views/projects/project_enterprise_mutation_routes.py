from __future__ import annotations

from flask import redirect, request, url_for

from utils.auth import login_required
from utils.csrf import validate_csrf
from views.projects import project_views as base


@base.project_bp.route("/<int:pid>/resources", methods=["POST"])
@login_required
def create_project_resource_request(pid):
    base._ensure_admin_or_manager()
    base._ensure_project_scope(pid, gate="projects.resources.create")
    if not validate_csrf():
        return "invalid csrf token", 400
    base._mutation_service().create_project_resource_request(pid, request.form)
    return redirect(url_for("project.view_project_resources", pid=pid))


@base.project_bp.route("/<int:pid>/production", methods=["POST"])
@login_required
def create_project_production_checklist(pid):
    base._ensure_admin_or_manager()
    base._ensure_project_scope(pid, gate="projects.production.create")
    if not validate_csrf():
        return "invalid csrf token", 400
    base._mutation_service().create_project_production_checklist(pid, request.form)
    return redirect(url_for("project.view_project_production", pid=pid))


@base.project_bp.route("/<int:pid>/risks", methods=["POST"])
@login_required
def create_project_risk(pid):
    base._ensure_admin_or_manager()
    base._ensure_project_scope(pid, gate="projects.risks.create")
    if not validate_csrf():
        return "invalid csrf token", 400
    payload = base._mutation_service().create_project_risk(pid, request.form)
    if payload.get("status") != "success":
        return redirect(url_for("project.view_project_risks", pid=pid))
    return redirect(url_for("project.view_project_risks", pid=pid))


@base.project_bp.route("/<int:pid>/quality", methods=["POST"])
@login_required
def create_project_quality_observation(pid):
    base._ensure_admin_or_manager()
    base._ensure_project_scope(pid, gate="projects.quality.create")
    if not validate_csrf():
        return "invalid csrf token", 400
    base._mutation_service().create_project_quality_observation(pid, request.form)
    return redirect(url_for("project.view_project_quality", pid=pid))


@base.project_bp.route("/<int:pid>/reporting", methods=["POST"])
@login_required
def create_project_reporting_signal(pid):
    base._ensure_admin_or_manager()
    base._ensure_project_scope(pid, gate="projects.reporting.create")
    if not validate_csrf():
        return "invalid csrf token", 400
    base._mutation_service().create_project_reporting_signal(pid, request.form)
    return redirect(url_for("project.view_project_reporting", pid=pid))
