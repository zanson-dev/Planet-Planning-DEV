from __future__ import annotations

from flask import jsonify, redirect, render_template, request, url_for

from views.projects import project_views as base


def _csrf_error():
    if request.headers.get("X-Requested-With") == "fetch" or request.is_json:
        return base._csrf_json_error()
    return "invalid csrf token", 400


@base.project_bp.route("/<int:pid>/budget/create", methods=["POST"])
@base.login_required
def create_project_budget(pid):
    base._ensure_admin_or_manager()
    base._ensure_project_scope(pid, gate="projects.budget.create")
    if not base.validate_csrf():
        return _csrf_error()
    payload = base._mutation_service().create_project_budget(pid, request.form)
    if payload["status"] == "missing_project":
        return redirect(url_for("project.list_projects"))
    if payload["status"] == "validation_error":
        return render_template(
            "views/project_budget.html",
            project=payload["project"],
            budget=None,
            error=payload["error"],
            categories=payload["categories"],
            items=payload["items"],
            summary=payload["summary"],
            items_by_cat=payload["items_by_cat"],
        )
    return redirect(url_for("project.view_project_budget", pid=pid))


@base.project_bp.route("/<int:pid>/budget/item", methods=["POST"])
@base.login_required
def add_budget_item(pid):
    base._ensure_admin_or_manager()
    base._ensure_project_scope(pid, gate="projects.budget.update")
    if not base.validate_csrf():
        return _csrf_error()
    payload = base._mutation_service().add_budget_items(pid, request.form)
    if payload["status"] == "missing_project":
        return redirect(url_for("project.list_projects"))
    if payload["status"] == "missing_budget":
        return redirect(url_for("project.view_project_budget", pid=pid))
    return redirect(url_for("project.view_project_budget", pid=pid))


@base.project_bp.route("/<int:pid>/budget/cleanup", methods=["POST"])
@base.login_required
def cleanup_budget_items(pid):
    base._ensure_admin_or_manager()
    base._ensure_project_scope(pid, gate="projects.budget.cleanup")
    if not base.validate_csrf():
        return _csrf_error()
    payload, status_code = base._mutation_service().cleanup_budget_items(pid)
    return jsonify(payload), status_code


@base.project_bp.route("/<int:pid>/budget/restore", methods=["POST"])
@base.login_required
def restore_budget_defaults(pid):
    base._ensure_admin_or_manager()
    base._ensure_project_scope(pid, gate="projects.budget.restore")
    if not base.validate_csrf():
        return _csrf_error()
    payload, status_code = base._mutation_service().restore_budget_defaults(pid)
    return jsonify(payload), status_code
