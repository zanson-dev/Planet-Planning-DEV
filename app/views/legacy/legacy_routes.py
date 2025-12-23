from flask import Blueprint

from views.projects import project_views


legacy_bp = Blueprint("legacy", __name__)


@legacy_bp.get("/project")
@legacy_bp.get("/project/")
def legacy_project_list():
    return project_views.list_projects()


@legacy_bp.get("/project/<int:pid>")
def legacy_project_root(pid: int):
    return project_views.view_project_details(pid)


@legacy_bp.get("/project/<int:pid>/details")
def legacy_project_details(pid: int):
    return project_views.view_project_details(pid)


@legacy_bp.get("/project/<int:pid>/schedule")
def legacy_project_schedule(pid: int):
    return project_views.view_project_schedule(pid)


@legacy_bp.get("/project/<int:pid>/time")
def legacy_project_time(pid: int):
    return project_views.view_project_time(pid)


@legacy_bp.get("/project/<int:pid>/diary")
def legacy_project_diary(pid: int):
    return project_views.view_project_diary(pid)


@legacy_bp.get("/project/<int:pid>/logbook")
def legacy_project_logbook(pid: int):
    return project_views.view_project_logbook(pid)


@legacy_bp.get("/project/<int:pid>/issues")
def legacy_project_issues(pid: int):
    return project_views.view_project_issues(pid)


@legacy_bp.route("/project/<int:pid>/issues/data", methods=["GET", "POST"])
def legacy_project_issues_data(pid: int):
    return project_views.project_issues_data(pid)


@legacy_bp.delete("/project/<int:pid>/issues/<int:issue_id>")
def legacy_project_issue_delete(pid: int, issue_id: int):
    return project_views.delete_issue(pid, issue_id)


@legacy_bp.get("/project/<int:pid>/deviations")
def legacy_project_deviations(pid: int):
    return project_views.view_project_deviations(pid)


@legacy_bp.route("/project/<int:pid>/deviations/data", methods=["GET", "POST"])
def legacy_project_deviations_data(pid: int):
    return project_views.project_deviations_data(pid)


@legacy_bp.get("/project/<int:pid>/deviations/<int:deviation_id>")
def legacy_project_deviation_detail(pid: int, deviation_id: int):
    return project_views.view_deviation_detail(pid, deviation_id)


@legacy_bp.delete("/project/<int:pid>/deviations/<int:deviation_id>")
def legacy_project_deviation_delete(pid: int, deviation_id: int):
    return project_views.delete_deviation(pid, deviation_id)


@legacy_bp.post("/project/<int:pid>/deviations/<int:deviation_id>/notes")
def legacy_project_deviation_note_create(pid: int, deviation_id: int):
    return project_views.create_deviation_note(pid, deviation_id)


@legacy_bp.delete("/project/<int:pid>/deviations/<int:deviation_id>/notes/<int:note_id>")
def legacy_project_deviation_note_delete(pid: int, deviation_id: int, note_id: int):
    return project_views.delete_deviation_note(pid, deviation_id, note_id)


@legacy_bp.route("/project/<int:pid>/schedule/tasks", methods=["GET", "POST"])
def legacy_project_schedule_tasks(pid: int):
    return project_views.project_schedule_tasks(pid)


@legacy_bp.route("/project/schedule/tasks/<int:task_id>", methods=["PUT", "DELETE"])
def legacy_project_schedule_task_detail(task_id: int):
    return project_views.project_schedule_task_detail(task_id)


@legacy_bp.post("/project/schedule/tasks/<int:task_id>/dates")
def legacy_project_schedule_task_dates(task_id: int):
    return project_views.project_schedule_task_dates(task_id)


@legacy_bp.post("/project/<int:pid>/schedule/reorder")
def legacy_project_schedule_reorder(pid: int):
    return project_views.project_schedule_reorder(pid)


@legacy_bp.get("/project/<int:pid>/budget")
def legacy_project_budget(pid: int):
    return project_views.view_project_budget(pid)


@legacy_bp.post("/project/<int:pid>/budget/create")
def legacy_project_budget_create(pid: int):
    return project_views.create_project_budget(pid)


@legacy_bp.post("/project/<int:pid>/budget/item")
def legacy_project_budget_item(pid: int):
    return project_views.add_budget_item(pid)


@legacy_bp.post("/project/<int:pid>/budget/cleanup")
def legacy_project_budget_cleanup(pid: int):
    return project_views.cleanup_budget_items(pid)


@legacy_bp.post("/project/<int:pid>/budget/restore")
def legacy_project_budget_restore(pid: int):
    return project_views.restore_budget_defaults(pid)


@legacy_bp.get("/project/<int:pid>/cost-estimate")
def legacy_project_cost_estimate(pid: int):
    return project_views.view_project_cost_estimate(pid)


@legacy_bp.post("/project/<int:pid>/cost-estimate/create")
def legacy_project_cost_estimate_create(pid: int):
    return project_views.create_project_cost_estimate(pid)


@legacy_bp.post("/project/<int:pid>/cost-estimate/item")
def legacy_project_cost_estimate_item(pid: int):
    return project_views.add_cost_estimate_item(pid)


@legacy_bp.post("/project/<int:pid>/cost-estimate/item/add")
def legacy_project_cost_estimate_item_add(pid: int):
    return project_views.add_cost_estimate_item_single(pid)


@legacy_bp.post("/project/<int:pid>/cost-estimate/cleanup")
def legacy_project_cost_estimate_cleanup(pid: int):
    return project_views.cleanup_cost_estimate(pid)


@legacy_bp.post("/project/<int:pid>/cost-estimate/restore")
def legacy_project_cost_estimate_restore(pid: int):
    return project_views.restore_cost_defaults(pid)


@legacy_bp.post("/cost-estimate/item/<int:item_id>/delete")
def legacy_cost_estimate_item_delete(item_id: int):
    return project_views.delete_cost_estimate_item(item_id)


@legacy_bp.post("/cost-estimate/item/<int:item_id>/account")
def legacy_cost_estimate_item_account(item_id: int):
    return project_views.update_cost_estimate_item_account(item_id)


@legacy_bp.post("/project/create")
def legacy_project_create():
    return project_views.create_project_ajax()


@legacy_bp.post("/project/<int:pid>/update")
def legacy_project_update(pid: int):
    return project_views.update_project_ajax(pid)


@legacy_bp.post("/project/<int:pid>/delete")
def legacy_project_delete(pid: int):
    return project_views.delete_project(pid)


@legacy_bp.route("/project/<int:pid>/time-entries", methods=["GET", "POST"])
def legacy_project_time_entries(pid: int):
    return project_views.project_time_entries(pid)


@legacy_bp.route("/project/time-entries/<int:entry_id>", methods=["PUT", "DELETE"])
def legacy_project_time_entry_detail(entry_id: int):
    return project_views.time_entry_detail(entry_id)


@legacy_bp.route("/project/<int:pid>/diary", methods=["GET", "POST"])
def legacy_project_diary_data(pid: int):
    return project_views.project_diary(pid)


@legacy_bp.route("/project/diary/<int:diary_id>", methods=["PUT", "DELETE"])
def legacy_project_diary_entry_detail(diary_id: int):
    return project_views.diary_entry_detail(diary_id)


@legacy_bp.post("/project/diary/<int:diary_id>/images")
def legacy_project_diary_entry_images(diary_id: int):
    return project_views.diary_entry_images(diary_id)


@legacy_bp.get("/project/diary/image/<int:image_id>")
def legacy_project_diary_image_stream(image_id: int):
    return project_views.diary_image_stream(image_id)


@legacy_bp.delete("/project/diary/image/<int:image_id>")
def legacy_project_diary_image_delete(image_id: int):
    return project_views.diary_image_delete(image_id)
