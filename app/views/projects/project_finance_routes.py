from __future__ import annotations

from flask import jsonify, redirect, render_template, request, url_for

from views.projects import project_views as base


@base.project_bp.route("/<int:pid>/budget")
@base.login_required
def view_project_budget(pid):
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


@base.project_bp.route("/<int:pid>/budget/create", methods=["POST"])
@base.login_required
def create_project_budget(pid):
    base._ensure_admin_or_manager()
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
    payload, status_code = base._mutation_service().cleanup_budget_items(pid)
    return jsonify(payload), status_code


@base.project_bp.route("/<int:pid>/budget/restore", methods=["POST"])
@base.login_required
def restore_budget_defaults(pid):
    base._ensure_admin_or_manager()
    payload, status_code = base._mutation_service().restore_budget_defaults(pid)
    return jsonify(payload), status_code


@base.project_bp.route("/<int:pid>/cost-estimate")
@base.login_required
def view_project_cost_estimate(pid):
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


@base.project_bp.route("/<int:pid>/cost-estimate/create", methods=["POST"])
@base.login_required
def create_project_cost_estimate(pid):
    base._ensure_admin_or_manager()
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
    payload, status_code = base._mutation_service().add_cost_estimate_item_single(pid, request.get_json() or {})
    return jsonify(payload), status_code


@base.project_bp.route("/cost-estimate/item/<int:item_id>/delete", methods=["POST"])
@base.login_required
def delete_cost_estimate_item(item_id):
    base._ensure_admin_or_manager()
    payload, status_code = base._mutation_service().delete_cost_estimate_item(item_id)
    return jsonify(payload), status_code


@base.project_bp.route("/cost-estimate/item/<int:item_id>/account", methods=["POST"])
@base.login_required
def update_cost_estimate_item_account(item_id: int):
    base._ensure_admin_or_manager()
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
    payload, status_code = base._mutation_service().cleanup_cost_estimate(pid)
    return jsonify(payload), status_code


@base.project_bp.route("/<int:pid>/cost-estimate/restore", methods=["POST"])
@base.login_required
def restore_cost_defaults(pid):
    base._ensure_admin_or_manager()
    payload, status_code = base._mutation_service().restore_cost_defaults(pid)
    return jsonify(payload), status_code
