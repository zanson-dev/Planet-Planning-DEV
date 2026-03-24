from __future__ import annotations

from flask import redirect, request, url_for

from utils.auth import login_required
from utils.csrf import validate_csrf
from views.projects import project_views as base


@base.project_bp.route("/<int:pid>/structure", methods=["POST"])
@login_required
def create_project_lifecycle_event(pid):
    base._ensure_admin_or_manager()
    base._ensure_project_scope(pid, gate="projects.structure.create")
    if not validate_csrf():
        return "invalid csrf token", 400
    base._mutation_service().create_project_lifecycle_event(pid, request.form)
    return redirect(url_for("project.view_project_structure", pid=pid))


@base.project_bp.route("/<int:pid>/structure/command", methods=["POST"])
@login_required
def create_project_command_signal(pid):
    base._ensure_admin_or_manager()
    base._ensure_project_scope(pid, gate="projects.structure.command.create")
    if not validate_csrf():
        return "invalid csrf token", 400
    base._mutation_service().create_project_command_signal(pid, request.form)
    return redirect(url_for("project.view_project_structure", pid=pid))


@base.project_bp.route("/<int:pid>/structure/owner", methods=["POST"])
@login_required
def create_project_command_override(pid):
    base._ensure_admin_or_manager()
    base._ensure_project_scope(pid, gate="projects.structure.owner.create")
    if not validate_csrf():
        return "invalid csrf token", 400
    base._mutation_service().create_project_command_override(pid, request.form)
    return redirect(url_for("project.view_project_structure", pid=pid))


@base.project_bp.route("/<int:pid>/structure/lifecycle-stage", methods=["POST"])
@login_required
def create_project_lifecycle_stage_override(pid):
    base._ensure_admin_or_manager()
    base._ensure_project_scope(pid, gate="projects.structure.lifecycle_stage.create")
    if not validate_csrf():
        return "invalid csrf token", 400
    base._mutation_service().create_project_lifecycle_stage_override(pid, request.form)
    return redirect(url_for("project.view_project_structure", pid=pid))


@base.project_bp.route("/<int:pid>/corporate", methods=["POST"])
@login_required
def create_project_corporate_signal(pid):
    base._ensure_admin_or_manager()
    base._ensure_project_scope(pid, gate="projects.corporate.create")
    if not validate_csrf():
        return "invalid csrf token", 400
    base._mutation_service().create_project_corporate_signal(pid, request.form)
    return redirect(url_for("project.view_project_corporate", pid=pid))


@base.project_bp.route("/<int:pid>/wbs", methods=["POST"])
@login_required
def create_project_wbs_entry(pid):
    base._ensure_admin_or_manager()
    base._ensure_project_scope(pid, gate="projects.wbs.create")
    if not validate_csrf():
        return "invalid csrf token", 400
    base._mutation_service().create_project_wbs_entry(pid, request.form)
    return redirect(url_for("project.view_project_wbs", pid=pid))


@base.project_bp.route("/<int:pid>/contract", methods=["POST"])
@login_required
def create_project_contract_decision(pid):
    base._ensure_admin_or_manager()
    base._ensure_project_scope(pid, gate="projects.contract.create")
    if not validate_csrf():
        return "invalid csrf token", 400
    base._mutation_service().create_project_contract_decision(pid, request.form)
    return redirect(url_for("project.view_project_contract", pid=pid))
