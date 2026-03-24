from flask import Blueprint, g

from services.generated_services import ProjectService
from views.generated.common import (
    create_row,
    delete_row,
    get_row,
    list_rows,
    payload,
    update_row,
)


project_api_bp = Blueprint("project_api", __name__, url_prefix="/api/project")


def svc_project():
    return ProjectService(g.db)


@project_api_bp.route("/", methods=["GET"])
def list_project():
    return list_rows(svc_project)


@project_api_bp.route("/<int:project_id>", methods=["GET"])
def get_project(project_id):
    return get_row(svc_project, project_id)


@project_api_bp.route("/", methods=["POST"])
def create_project():
    data = payload()
    return create_row(
        svc_project,
        data.get("project"),
        data.get("description"),
        data.get("create_date"),
        data.get("update_date"),
        data.get("updated_by"),
        data.get("calendar_id"),
        data.get("color_id"),
        data.get("user_id"),
        data.get("archive_id"),
        data.get("team_id"),
        data.get("current_status_id"),
        data.get("issue_id"),
        data.get("user_role_id"),
        data.get("type_id"),
        data.get("location_id"),
        data.get("schematics_id"),
        data.get("cost_estimate_id"),
        data.get("budget_id"),
        data.get("diviation_exist"),
        data.get("priority_id"),
    )


@project_api_bp.route("/<int:project_id>", methods=["PUT", "PATCH"])
def update_project(project_id):
    data = payload()
    return update_row(
        svc_project,
        project_id,
        data.get("project"),
        data.get("description"),
        data.get("create_date"),
        data.get("update_date"),
        data.get("updated_by"),
        data.get("calendar_id"),
        data.get("color_id"),
        data.get("user_id"),
        data.get("archive_id"),
        data.get("team_id"),
        data.get("current_status_id"),
        data.get("issue_id"),
        data.get("user_role_id"),
        data.get("type_id"),
        data.get("location_id"),
        data.get("schematics_id"),
        data.get("cost_estimate_id"),
        data.get("budget_id"),
        data.get("diviation_exist"),
        data.get("priority_id"),
    )


@project_api_bp.route("/<int:project_id>", methods=["DELETE"])
def delete_project(project_id):
    return delete_row(svc_project, project_id)


PROJECT_ENTITY_META_BLUEPRINTS = [
    project_api_bp,
]
