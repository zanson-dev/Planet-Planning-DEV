from __future__ import annotations

from collections.abc import Callable

from flask import Blueprint

from views.projects import project_views


legacy_bp = Blueprint("legacy", __name__)


def _register_legacy_rule(
    rule: str,
    endpoint: str,
    view_func: Callable,
    *,
    methods: list[str] | None = None,
) -> None:
    legacy_bp.add_url_rule(rule, endpoint, view_func, methods=methods)


def _project_view_handler(target: str) -> Callable:
    def handler(**kwargs):
        return getattr(project_views, target)(**kwargs)

    return handler


def _project_multi_rule(
    endpoint: str,
    target: str,
    *rules: str,
    methods: list[str] | None = None,
) -> None:
    handler = _project_view_handler(target)
    for index, rule in enumerate(rules):
        endpoint_name = endpoint if index == 0 else f"{endpoint}_{index}"
        _register_legacy_rule(rule, endpoint_name, handler, methods=methods)


_project_multi_rule("legacy_project_list", "list_projects", "/project", "/project/", methods=["GET"])
_project_multi_rule("legacy_project_root", "view_project_details", "/project/<int:pid>", methods=["GET"])
_project_multi_rule("legacy_project_details", "view_project_details", "/project/<int:pid>/details", methods=["GET"])
_project_multi_rule("legacy_project_structure", "view_project_structure", "/project/<int:pid>/structure", methods=["GET"])
<<<<<<< Updated upstream
_project_multi_rule("legacy_project_structure_create", "create_project_lifecycle_event", "/project/<int:pid>/structure", methods=["POST"])
_project_multi_rule("legacy_project_structure_command_create", "create_project_command_signal", "/project/<int:pid>/structure/command", methods=["POST"])
_project_multi_rule("legacy_project_structure_owner_create", "create_project_command_override", "/project/<int:pid>/structure/owner", methods=["POST"])
_project_multi_rule("legacy_project_structure_lifecycle_stage_create", "create_project_lifecycle_stage_override", "/project/<int:pid>/structure/lifecycle-stage", methods=["POST"])
_project_multi_rule("legacy_project_corporate", "view_project_corporate", "/project/<int:pid>/corporate", methods=["GET"])
_project_multi_rule("legacy_project_corporate_create", "create_project_corporate_signal", "/project/<int:pid>/corporate", methods=["POST"])
_project_multi_rule("legacy_project_wbs", "view_project_wbs", "/project/<int:pid>/wbs", methods=["GET"])
_project_multi_rule("legacy_project_wbs_create", "create_project_wbs_entry", "/project/<int:pid>/wbs", methods=["POST"])
_project_multi_rule("legacy_project_contract", "view_project_contract", "/project/<int:pid>/contract", methods=["GET"])
_project_multi_rule("legacy_project_contract_create", "create_project_contract_decision", "/project/<int:pid>/contract", methods=["POST"])
_project_multi_rule("legacy_project_procurement", "view_project_procurement", "/project/<int:pid>/procurement", methods=["GET"])
_project_multi_rule("legacy_project_procurement_create", "create_project_change_order", "/project/<int:pid>/procurement", methods=["POST"])
_project_multi_rule("legacy_project_procurement_supplier_create", "create_project_supplier_signal", "/project/<int:pid>/procurement/supplier", methods=["POST"])
_project_multi_rule("legacy_project_resources", "view_project_resources", "/project/<int:pid>/resources", methods=["GET"])
_project_multi_rule("legacy_project_resources_create", "create_project_resource_request", "/project/<int:pid>/resources", methods=["POST"])
_project_multi_rule("legacy_project_production", "view_project_production", "/project/<int:pid>/production", methods=["GET"])
_project_multi_rule("legacy_project_production_create", "create_project_production_checklist", "/project/<int:pid>/production", methods=["POST"])
_project_multi_rule("legacy_project_risks", "view_project_risks", "/project/<int:pid>/risks", methods=["GET"])
_project_multi_rule("legacy_project_risks_create", "create_project_risk", "/project/<int:pid>/risks", methods=["POST"])
_project_multi_rule("legacy_project_quality", "view_project_quality", "/project/<int:pid>/quality", methods=["GET"])
_project_multi_rule("legacy_project_quality_create", "create_project_quality_observation", "/project/<int:pid>/quality", methods=["POST"])
_project_multi_rule("legacy_project_documents", "view_project_documents", "/project/<int:pid>/documents", methods=["GET"])
_project_multi_rule("legacy_project_documents_create", "create_project_document", "/project/<int:pid>/documents", methods=["POST"])
_project_multi_rule("legacy_project_reporting", "view_project_reporting", "/project/<int:pid>/reporting", methods=["GET"])
_project_multi_rule("legacy_project_reporting_create", "create_project_reporting_signal", "/project/<int:pid>/reporting", methods=["POST"])
_project_multi_rule("legacy_project_schedule", "view_project_schedule", "/project/<int:pid>/schedule", methods=["GET"])
_project_multi_rule("legacy_project_schedule_create", "create_project_schedule_signal", "/project/<int:pid>/schedule", methods=["POST"])
=======
_project_multi_rule("legacy_project_contract", "view_project_contract", "/project/<int:pid>/contract", methods=["GET"])
_project_multi_rule("legacy_project_procurement", "view_project_procurement", "/project/<int:pid>/procurement", methods=["GET"])
_project_multi_rule("legacy_project_resources", "view_project_resources", "/project/<int:pid>/resources", methods=["GET"])
_project_multi_rule("legacy_project_documents", "view_project_documents", "/project/<int:pid>/documents", methods=["GET"])
_project_multi_rule("legacy_project_schedule", "view_project_schedule", "/project/<int:pid>/schedule", methods=["GET"])
>>>>>>> Stashed changes
_project_multi_rule("legacy_project_time", "view_project_time", "/project/<int:pid>/time", methods=["GET"])
_project_multi_rule("legacy_project_diary", "view_project_diary", "/project/<int:pid>/diary", methods=["GET"])
_project_multi_rule("legacy_project_logbook", "view_project_logbook", "/project/<int:pid>/logbook", methods=["GET"])
_project_multi_rule("legacy_project_issues", "view_project_issues", "/project/<int:pid>/issues", methods=["GET"])
_project_multi_rule(
    "legacy_project_issues_data",
    "project_issues_data",
    "/project/<int:pid>/issues/data",
    methods=["GET", "POST"],
)
_project_multi_rule(
    "legacy_project_issue_delete",
    "delete_issue",
    "/project/<int:pid>/issues/<int:issue_id>",
    methods=["DELETE"],
)
_project_multi_rule("legacy_project_deviations", "view_project_deviations", "/project/<int:pid>/deviations", methods=["GET"])
_project_multi_rule(
    "legacy_project_deviations_data",
    "project_deviations_data",
    "/project/<int:pid>/deviations/data",
    methods=["GET", "POST"],
)
_project_multi_rule(
    "legacy_project_deviation_detail",
    "view_deviation_detail",
    "/project/<int:pid>/deviations/<int:deviation_id>",
    methods=["GET"],
)
_project_multi_rule(
    "legacy_project_deviation_delete",
    "delete_deviation",
    "/project/<int:pid>/deviations/<int:deviation_id>",
    methods=["DELETE"],
)
_project_multi_rule(
    "legacy_project_deviation_note_create",
    "create_deviation_note",
    "/project/<int:pid>/deviations/<int:deviation_id>/notes",
    methods=["POST"],
)
_project_multi_rule(
    "legacy_project_deviation_note_delete",
    "delete_deviation_note",
    "/project/<int:pid>/deviations/<int:deviation_id>/notes/<int:note_id>",
    methods=["DELETE"],
)
_project_multi_rule(
    "legacy_project_schedule_tasks",
    "project_schedule_tasks",
    "/project/<int:pid>/schedule/tasks",
    methods=["GET", "POST"],
)
_project_multi_rule(
    "legacy_project_schedule_task_detail",
    "project_schedule_task_detail",
    "/project/schedule/tasks/<int:task_id>",
    methods=["PUT", "DELETE"],
)
_project_multi_rule(
    "legacy_project_schedule_task_dates",
    "project_schedule_task_dates",
    "/project/schedule/tasks/<int:task_id>/dates",
    methods=["POST"],
)
_project_multi_rule(
    "legacy_project_schedule_reorder",
    "project_schedule_reorder",
    "/project/<int:pid>/schedule/reorder",
    methods=["POST"],
)
_project_multi_rule("legacy_project_budget", "view_project_budget", "/project/<int:pid>/budget", methods=["GET"])
_project_multi_rule(
    "legacy_project_budget_create",
    "create_project_budget",
    "/project/<int:pid>/budget/create",
    methods=["POST"],
)
_project_multi_rule(
    "legacy_project_budget_item",
    "add_budget_item",
    "/project/<int:pid>/budget/item",
    methods=["POST"],
)
_project_multi_rule(
    "legacy_project_budget_cleanup",
    "cleanup_budget_items",
    "/project/<int:pid>/budget/cleanup",
    methods=["POST"],
)
_project_multi_rule(
    "legacy_project_budget_restore",
    "restore_budget_defaults",
    "/project/<int:pid>/budget/restore",
    methods=["POST"],
)
_project_multi_rule(
    "legacy_project_cost_estimate",
    "view_project_cost_estimate",
    "/project/<int:pid>/cost-estimate",
    methods=["GET"],
)
_project_multi_rule(
    "legacy_project_cost_estimate_create",
    "create_project_cost_estimate",
    "/project/<int:pid>/cost-estimate/create",
    methods=["POST"],
)
_project_multi_rule(
    "legacy_project_cost_estimate_item",
    "add_cost_estimate_item",
    "/project/<int:pid>/cost-estimate/item",
    methods=["POST"],
)
_project_multi_rule(
    "legacy_project_cost_estimate_item_add",
    "add_cost_estimate_item_single",
    "/project/<int:pid>/cost-estimate/item/add",
    methods=["POST"],
)
_project_multi_rule(
    "legacy_project_cost_estimate_cleanup",
    "cleanup_cost_estimate",
    "/project/<int:pid>/cost-estimate/cleanup",
    methods=["POST"],
)
_project_multi_rule(
    "legacy_project_cost_estimate_restore",
    "restore_cost_defaults",
    "/project/<int:pid>/cost-estimate/restore",
    methods=["POST"],
)
_project_multi_rule(
    "legacy_cost_estimate_item_delete",
    "delete_cost_estimate_item",
    "/cost-estimate/item/<int:item_id>/delete",
    methods=["POST"],
)
_project_multi_rule(
    "legacy_cost_estimate_item_account",
    "update_cost_estimate_item_account",
    "/cost-estimate/item/<int:item_id>/account",
    methods=["POST"],
)
_project_multi_rule("legacy_project_create", "create_project_ajax", "/project/create", methods=["POST"])
_project_multi_rule("legacy_project_update", "update_project_ajax", "/project/<int:pid>/update", methods=["POST"])
_project_multi_rule("legacy_project_delete", "delete_project", "/project/<int:pid>/delete", methods=["POST"])
_project_multi_rule(
    "legacy_project_time_entries",
    "project_time_entries",
    "/project/<int:pid>/time-entries",
    methods=["GET", "POST"],
)
_project_multi_rule(
    "legacy_project_time_entry_detail",
    "time_entry_detail",
    "/project/time-entries/<int:entry_id>",
    methods=["PUT", "DELETE"],
)
_project_multi_rule(
    "legacy_project_diary_data",
    "project_diary",
    "/project/<int:pid>/diary",
    methods=["GET", "POST"],
)
_project_multi_rule(
    "legacy_project_diary_entry_detail",
    "diary_entry_detail",
    "/project/diary/<int:diary_id>",
    methods=["PUT", "DELETE"],
)
_project_multi_rule(
    "legacy_project_diary_entry_images",
    "diary_entry_images",
    "/project/diary/<int:diary_id>/images",
    methods=["POST"],
)
_project_multi_rule(
    "legacy_project_diary_image_stream",
    "diary_image_stream",
    "/project/diary/image/<int:image_id>",
    methods=["GET"],
)
_project_multi_rule(
    "legacy_project_diary_image_delete",
    "diary_image_delete",
    "/project/diary/image/<int:image_id>",
    methods=["DELETE"],
)
