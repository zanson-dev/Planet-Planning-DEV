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
