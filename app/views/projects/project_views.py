<<<<<<< Updated upstream
from flask import request

from views.projects.project_base import *  # noqa: F401,F403


def _ensure_project_scope(pid: int, *, gate: str) -> None:
    if _can_access_project(pid):
        return
    from flask import abort

    log_scope_denied(gate=gate, resource="project", resource_id=int(pid))
    abort(403)


from views.projects.project_budget_mutation_routes import (
    add_budget_item,
    cleanup_budget_items,
    create_project_budget,
    restore_budget_defaults,
)
from views.projects.project_budget_read_routes import (
    view_project_budget,
)
from views.projects.project_core_mutation_routes import (
    create_project_ajax,
    delete_project,
    update_project_ajax,
)
from views.projects.project_core_read_routes import (
    list_projects,
)
from views.projects.project_cost_estimate_mutation_routes import (
    add_cost_estimate_item,
    add_cost_estimate_item_single,
    cleanup_cost_estimate,
    create_project_cost_estimate,
    delete_cost_estimate_item,
    restore_cost_defaults,
    update_cost_estimate_item_account,
)
from views.projects.project_cost_estimate_read_routes import (
    view_project_cost_estimate,
)
from views.projects.project_details_mutation_routes import (
    set_invoice_approvers,
)
from views.projects.project_details_read_routes import (
    view_project_details,
)
from views.projects.project_diary_entry_routes import (
    diary_entry_detail,
    project_diary,
    view_project_diary,
)
from views.projects.project_diary_image_routes import (
    diary_entry_images,
    diary_image_delete,
    diary_image_stream,
)
from views.projects.project_documents_mutation_routes import (
    create_project_document,
)
from views.projects.project_documents_read_routes import (
    view_project_documents,
)
from views.projects.project_economy_routes import project_economy_overview
from views.projects.project_enterprise_mutation_routes import (
    create_project_production_checklist,
    create_project_quality_observation,
    create_project_reporting_signal,
    create_project_resource_request,
    create_project_risk,
)
from views.projects.project_enterprise_read_routes import (
    view_project_production,
    view_project_quality,
    view_project_reporting,
    view_project_resources,
    view_project_risks,
)
from views.projects.project_issue_deviation_mutation_routes import (
    create_deviation as _create_deviation,
    create_deviation_note,
    create_issue as _create_issue,
    delete_deviation,
    delete_deviation_note,
    delete_issue,
    toggle_deviation,
)
from views.projects.project_issue_deviation_read_routes import (
    project_deviations_data as _project_deviations_data_get,
    project_issues_data as _project_issues_data_get,
    view_deviation_detail,
    view_project_deviations,
    view_project_issues,
)
from views.projects.project_procurement_mutation_routes import (
    create_project_change_order,
    create_project_supplier_signal,
)
from views.projects.project_procurement_read_routes import (
    view_project_procurement,
)
from views.projects.project_schedule_mutation_routes import (
    create_project_schedule_signal,
)
from views.projects.project_schedule_read_routes import (
    view_project_schedule,
)
from views.projects.project_schedule_task_mutation_routes import (
    create_project_schedule_task as _create_project_schedule_task,
    project_schedule_reorder,
    project_schedule_task_dates,
    project_schedule_task_detail,
)
from views.projects.project_schedule_task_read_routes import (
    project_schedule_tasks as _project_schedule_tasks_get,
)
from views.projects.project_structure_mutation_routes import (
    create_project_command_override,
    create_project_command_signal,
    create_project_contract_decision,
    create_project_corporate_signal,
    create_project_lifecycle_event,
    create_project_lifecycle_stage_override,
    create_project_wbs_entry,
)
from views.projects.project_structure_read_routes import (
    view_project_contract,
    view_project_corporate,
    view_project_structure,
    view_project_wbs,
)
from views.projects.project_time_mutation_routes import (
    create_project_time_entry as _create_project_time_entry,
    create_time_entry_global as _create_time_entry_global,
    time_entry_detail,
)
from views.projects.project_time_read_routes import (
    project_time_entries as _project_time_entries_get,
    time_entries_global as _time_entries_global_get,
    time_overview,
    view_project_logbook,
    view_project_time,
    view_time_entries,
)
=======
from flask import Blueprint, render_template, request, redirect, g, url_for, jsonify, session, current_app
from werkzeug.utils import secure_filename
import os
from pathlib import Path
import uuid
from datetime import datetime, timedelta
from utils.auth import login_required
from utils.csrf import validate_csrf
from services.project_mutation_service import ProjectMutationService
from services.project_query_service import ProjectQueryService
from services.project_service import ProjectService
from database.lifecycle import open_db
from dao.generated_daos import IssuesDAO
from invoices.models.accounting import AccountsStore
from scaffold.permissions import user_roles
>>>>>>> Stashed changes


<<<<<<< Updated upstream
def project_issues_data(pid):
    if request.method == "POST":
        return _create_issue(pid)
    return _project_issues_data_get(pid)


def project_deviations_data(pid):
    if request.method == "POST":
        return _create_deviation(pid)
    return _project_deviations_data_get(pid)


def project_schedule_tasks(pid):
    if request.method == "POST":
        return _create_project_schedule_task(pid)
    return _project_schedule_tasks_get(pid)


def project_time_entries(pid):
    if request.method == "POST":
        return _create_project_time_entry(pid)
    return _project_time_entries_get(pid)


def time_entries_global():
    if request.method == "POST":
        return _create_time_entry_global()
    return _time_entries_global_get()
=======

project_bp = Blueprint("project", __name__, url_prefix="/projects/active")
time_bp = Blueprint("time", __name__, url_prefix="")


def svc():
    db = getattr(g, "db", None) or open_db()
    return ProjectService(db)


def _ensure_admin_or_manager():
    roles = user_roles()
    if not ({"ADMIN", "MANAGER"} & roles):
        from flask import abort

        abort(403)


def _ensure_economy_viewer():
    _ensure_admin_or_manager()


def _user_id() -> int | None:
    uid = None
    try:
        user = session.get("user") or {}
        uid = user.get("user_id") or user.get("id")
    except Exception:
        uid = None
    try:
        return int(uid) if uid is not None else None
    except Exception:
        return None


def _app_logger():
    try:
        return current_app.extensions.get("app_logger")
    except Exception:
        return None


def _csrf_json_error():
    return jsonify({"status": "error", "message": "invalid csrf token"}), 400


def _mutation_service() -> ProjectMutationService:
    return ProjectMutationService(g.db, actor_user_id=_user_id(), logger=_app_logger())


def _query_service() -> ProjectQueryService:
    return ProjectQueryService(g.db)


# GET list HTML
@project_bp.route("")
@project_bp.route("/")
@login_required
def list_projects():
    project = svc().get_all_projects()
    return render_template("views/project_list.html", project=project)


# ---------------------------------------------
# VIEW: PROJECT GANTT / SCHEDULE
# ---------------------------------------------
@project_bp.route("/<int:pid>/schedule")
@login_required
def view_project_schedule(pid):
    bundle = _query_service().get_project_schedule_bundle(pid)
    if not bundle:
        return redirect(url_for("project.list_projects"))
    return render_template(
        "views/project_gantt.html",
        project=bundle["project"],
        tasks=bundle["tasks"],
        summary=bundle["summary"],
    )


@project_bp.route("/<int:pid>/details")
@login_required
def view_project_details(pid):
    roles = user_roles()
    can_edit_invoice_approvers = "ADMIN" in roles or "MANAGER" in roles
    bundle = _query_service().get_project_details_bundle(
        pid,
        include_invoice_controls=can_edit_invoice_approvers,
    )
    if not bundle:
        return redirect(url_for("project.list_projects"))

    return render_template(
        "views/project_details.html",
        project=bundle["project"],
        issues=bundle["issues"],
        diary_entries=bundle["diary_entries"],
        deviations=bundle["deviations"],
        project_documents=bundle["project_documents"],
        invoice_approvers=bundle["invoice_approvers"],
        users=bundle["users"],
        can_edit_invoice_approvers=can_edit_invoice_approvers,
    )


@project_bp.route("/<int:pid>/documents")
@login_required
def view_project_documents(pid):
    bundle = _query_service().get_project_documents_bundle(pid)
    if not bundle:
        return redirect(url_for("project.list_projects"))
    return render_template(
        "views/project_documents.html",
        project=bundle["project"],
        documents=bundle["documents"],
        summary=bundle["summary"],
        revision_log=bundle["revision_log"],
        linked_flows=bundle["linked_flows"],
    )


@project_bp.route("/<int:pid>/structure")
@login_required
def view_project_structure(pid):
    bundle = _query_service().get_project_structure_bundle(pid)
    if not bundle:
        return redirect(url_for("project.list_projects"))
    return render_template(
        "views/project_structure.html",
        project=bundle["project"],
        corporate_context=bundle["corporate_context"],
        command_structure=bundle["command_structure"],
        lifecycle=bundle["lifecycle"],
        wbs_preview=bundle["wbs_preview"],
        contracts=bundle["contracts"],
    )


@project_bp.route("/<int:pid>/contract")
@login_required
def view_project_contract(pid):
    bundle = _query_service().get_project_contract_bundle(pid)
    if not bundle:
        return redirect(url_for("project.list_projects"))
    return render_template(
        "views/project_contract.html",
        project=bundle["project"],
        corporate_context=bundle["corporate_context"],
        contracts=bundle["contracts"],
        governance=bundle["governance"],
        contract_summary=bundle["contract_summary"],
    )


@project_bp.route("/<int:pid>/procurement")
@login_required
def view_project_procurement(pid):
    bundle = _query_service().get_project_procurement_bundle(pid)
    if not bundle:
        return redirect(url_for("project.list_projects"))
    return render_template(
        "views/project_procurement.html",
        project=bundle["project"],
        procurement_items=bundle["procurement_items"],
        summary=bundle["summary"],
    )


@project_bp.route("/<int:pid>/resources")
@login_required
def view_project_resources(pid):
    bundle = _query_service().get_project_resources_bundle(pid)
    if not bundle:
        return redirect(url_for("project.list_projects"))
    return render_template(
        "views/project_resources.html",
        project=bundle["project"],
        staffing=bundle["staffing"],
        machines=bundle["machines"],
        materials=bundle["materials"],
        summary=bundle["summary"],
    )


@project_bp.route("/economy")
@login_required
def project_economy_overview():
    _ensure_economy_viewer()

    # Ensure invoicing tables exist even if the user hasn't visited invoicing pages yet.
    from invoices.models.accounting import ensure_accounting_schema
    from invoices.models.schema import ensure_invoice_schema
    from invoices.models.workflow import ensure_workflow_schema

    ensure_invoice_schema(g.db)
    ensure_accounting_schema(g.db)
    ensure_workflow_schema(g.db)

    bundle = _query_service().get_project_economy_overview_bundle()
    return render_template("views/project_economy_overview.html", projects=bundle["projects"], summary=bundle["summary"])


@project_bp.route("/<int:pid>/invoice-approvers", methods=["POST"])
@login_required
def set_invoice_approvers(pid: int):
    _ensure_admin_or_manager()

    def _int_or_none(key: str) -> int | None:
        raw = (request.form.get(key) or "").strip()
        if not raw:
            return None
        try:
            return int(raw)
        except Exception:
            return None

    team_leader_user_id = _int_or_none("team_leader_user_id")
    project_manager_user_id = _int_or_none("project_manager_user_id")

    _mutation_service().set_invoice_approvers(
        pid,
        team_leader_user_id=team_leader_user_id,
        project_manager_user_id=project_manager_user_id,
    )

    return redirect(url_for("project.view_project_details", pid=pid))

# ---------------------------------------------
# AJAX: CREATE NEW PROJECT
# ---------------------------------------------
@project_bp.route("/create", methods=["POST"])
@login_required
def create_project_ajax():
    _ensure_admin_or_manager()
    if not validate_csrf():
        return _csrf_json_error()
    data = request.get_json()
    try:
        start_at = int(current_app.config.get("PROJECT_ACCOUNT_START_AT") or 5000)
    except Exception:
        start_at = 5000
    payload = _mutation_service().create_project(
        data,
        auto_create_account=bool(current_app.config.get("PROJECT_ACCOUNT_AUTO_CREATE", True)),
        project_account_start_at=start_at,
    )
    return jsonify(payload)


# ---------------------------------------------
# AJAX: EDIT PROJECT
# ---------------------------------------------
@project_bp.route("/<int:pid>/update", methods=["POST"])
@login_required
def update_project_ajax(pid):
    _ensure_admin_or_manager()
    if not validate_csrf():
        return _csrf_json_error()
    data = request.get_json()
    return jsonify(_mutation_service().update_project(pid, data))


# ---------------------------------------------
# AJAX: DELETE PROJECT
# ---------------------------------------------
@project_bp.route("/<int:pid>/delete", methods=["POST"])
@login_required
def delete_project(pid):
    _ensure_admin_or_manager()
    if not validate_csrf():
        return _csrf_json_error()
    return jsonify(_mutation_service().delete_project(pid))


from views.projects.project_finance_routes import (
    add_budget_item,
    add_cost_estimate_item,
    add_cost_estimate_item_single,
    cleanup_budget_items,
    cleanup_cost_estimate,
    create_project_budget,
    create_project_cost_estimate,
    delete_cost_estimate_item,
    restore_budget_defaults,
    restore_cost_defaults,
    update_cost_estimate_item_account,
    view_project_budget,
    view_project_cost_estimate,
)
from views.projects.project_ops_routes import (
    create_deviation_note,
    delete_deviation,
    delete_deviation_note,
    delete_issue,
    diary_entry_detail,
    diary_entry_images,
    diary_image_delete,
    diary_image_stream,
    project_deviations_data,
    project_diary,
    project_issues_data,
    project_schedule_reorder,
    project_schedule_task_dates,
    project_schedule_task_detail,
    project_schedule_tasks,
    project_time_entries,
    time_entries_global,
    time_entry_detail,
    time_overview,
    toggle_deviation,
    view_deviation_detail,
    view_project_deviations,
    view_project_diary,
    view_project_issues,
    view_project_logbook,
    view_project_time,
    view_time_entries,
)
>>>>>>> Stashed changes
