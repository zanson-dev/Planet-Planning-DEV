from __future__ import annotations

from flask import jsonify, redirect, request, url_for

from views.projects import project_views as base


def _csrf_error():
    if request.headers.get("X-Requested-With") == "fetch" or request.is_json:
        return base._csrf_json_error()
    return "invalid csrf token", 400


@base.project_bp.route("/<int:pid>/cost-estimate/create", methods=["POST"])
@base.login_required
def create_project_cost_estimate(pid):
    base._ensure_admin_or_manager()
    base._ensure_project_scope(pid, gate="projects.cost_estimate.create")
    if not base.validate_csrf():
        return _csrf_error()
    payload = base._mutation_service().create_project_cost_estimate(pid, request.form)
    if payload["status"] == "missing_project":
        return redirect(url_for("project.list_projects"))
    if payload["status"] == "missing_total":
        return redirect(url_for("project.view_project_cost_estimate", pid=pid))
    return redirect(url_for("project.view_project_cost_estimate", pid=pid))


@base.project_bp.route("/<int:pid>/cost-estimate/item", methods=["POST"])
@base.login_required
def add_cost_estimate_item(pid):
    base._ensure_admin_or_manager()
    base._ensure_project_scope(pid, gate="projects.cost_estimate.update")
    if not base.validate_csrf():
        return _csrf_error()
    payload = base._mutation_service().add_cost_estimate_items(pid, request.form)
    if payload["status"] == "missing_project":
        return redirect(url_for("project.list_projects"))
    if payload["status"] == "missing_cost_estimate":
        return redirect(url_for("project.view_project_cost_estimate", pid=pid))
    return redirect(url_for("project.view_project_cost_estimate", pid=pid))


@base.project_bp.route("/<int:pid>/cost-estimate/item/add", methods=["POST"])
@base.login_required
def add_cost_estimate_item_single(pid):
    base._ensure_admin_or_manager()
    base._ensure_project_scope(pid, gate="projects.cost_estimate.add_single")
    if not base.validate_csrf():
        return _csrf_error()
    payload, status_code = base._mutation_service().add_cost_estimate_item_single(pid, request.get_json() or {})
    return jsonify(payload), status_code


@base.project_bp.route("/cost-estimate/item/<int:item_id>/delete", methods=["POST"])
@base.login_required
def delete_cost_estimate_item(item_id):
    base._ensure_admin_or_manager()
    pid = base._project_id_for_cost_estimate_item(item_id)
    if pid is not None:
        base._ensure_project_scope(pid, gate="projects.cost_estimate.item.delete")
    if not base.validate_csrf():
        return _csrf_error()
    payload, status_code = base._mutation_service().delete_cost_estimate_item(item_id)
    return jsonify(payload), status_code


@base.project_bp.route("/cost-estimate/item/<int:item_id>/account", methods=["POST"])
@base.login_required
def update_cost_estimate_item_account(item_id: int):
    base._ensure_admin_or_manager()
    pid = base._project_id_for_cost_estimate_item(item_id)
    if pid is not None:
        base._ensure_project_scope(pid, gate="projects.cost_estimate.item.account")
    if not base.validate_csrf():
        return _csrf_error()
    account_number = (request.form.get("account_number") or "").strip() or None
    payload, status_code = base._mutation_service().update_cost_estimate_item_account(item_id, account_number)
    if status_code != 200:
        return jsonify(payload), status_code

    if request.headers.get("X-Requested-With") == "fetch":
        return jsonify(payload), status_code

    pid = payload.get("project_id")
    if not pid:
        return redirect(url_for("project.list_projects"))
    return redirect(url_for("project.view_project_cost_estimate", pid=pid))


@base.project_bp.route("/<int:pid>/cost-estimate/cleanup", methods=["POST"])
@base.login_required
def cleanup_cost_estimate(pid):
    base._ensure_admin_or_manager()
    base._ensure_project_scope(pid, gate="projects.cost_estimate.cleanup")
    if not base.validate_csrf():
        return _csrf_error()
    payload, status_code = base._mutation_service().cleanup_cost_estimate(pid)
    return jsonify(payload), status_code


@base.project_bp.route("/<int:pid>/cost-estimate/restore", methods=["POST"])
@base.login_required
def restore_cost_defaults(pid):
    base._ensure_admin_or_manager()
    base._ensure_project_scope(pid, gate="projects.cost_estimate.restore")
    if not base.validate_csrf():
        return _csrf_error()
    payload, status_code = base._mutation_service().restore_cost_defaults(pid)
    return jsonify(payload), status_code
