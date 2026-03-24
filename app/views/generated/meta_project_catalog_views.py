from flask import Blueprint, g

from services.generated_services import (
    PriorityListService,
    ProjectArchiveService,
    ProjectStatusService,
    ProjectTypeService,
)
from views.generated.common import (
    create_row,
    delete_row,
    get_row,
    list_rows,
    payload,
    update_row,
)


priority_list_bp = Blueprint("priority_list", __name__, url_prefix="/api/priority_list")


def svc_priority_list():
    return PriorityListService(g.db)


@priority_list_bp.route("/", methods=["GET"])
def list_priority_list():
    return list_rows(svc_priority_list)


@priority_list_bp.route("/<int:priority_id>", methods=["GET"])
def get_priority_list(priority_id):
    return get_row(svc_priority_list, priority_id)


@priority_list_bp.route("/", methods=["POST"])
def create_priority_list():
    data = payload()
    return create_row(svc_priority_list, data.get("priority_name"))


@priority_list_bp.route("/<int:priority_id>", methods=["PUT", "PATCH"])
def update_priority_list(priority_id):
    data = payload()
    return update_row(svc_priority_list, priority_id, data.get("priority_name"))


@priority_list_bp.route("/<int:priority_id>", methods=["DELETE"])
def delete_priority_list(priority_id):
    return delete_row(svc_priority_list, priority_id)


project_archive_bp = Blueprint("project_archive", __name__, url_prefix="/api/project_archive")


def svc_project_archive():
    return ProjectArchiveService(g.db)


@project_archive_bp.route("/", methods=["GET"])
def list_project_archive():
    return list_rows(svc_project_archive)


@project_archive_bp.route("/<int:archive_id>", methods=["GET"])
def get_project_archive(archive_id):
    return get_row(svc_project_archive, archive_id)


@project_archive_bp.route("/", methods=["POST"])
def create_project_archive():
    data = payload()
    return create_row(svc_project_archive, data.get("archived"), data.get("archive_date"))


@project_archive_bp.route("/<int:archive_id>", methods=["PUT", "PATCH"])
def update_project_archive(archive_id):
    data = payload()
    return update_row(svc_project_archive, archive_id, data.get("archived"), data.get("archive_date"))


@project_archive_bp.route("/<int:archive_id>", methods=["DELETE"])
def delete_project_archive(archive_id):
    return delete_row(svc_project_archive, archive_id)


project_status_bp = Blueprint("project_status", __name__, url_prefix="/api/project_status")


def svc_project_status():
    return ProjectStatusService(g.db)


@project_status_bp.route("/", methods=["GET"])
def list_project_status():
    return list_rows(svc_project_status)


@project_status_bp.route("/<int:status_id>", methods=["GET"])
def get_project_status(status_id):
    return get_row(svc_project_status, status_id)


@project_status_bp.route("/", methods=["POST"])
def create_project_status():
    data = payload()
    return create_row(svc_project_status, data.get("status_name"), data.get("status_priority"))


@project_status_bp.route("/<int:status_id>", methods=["PUT", "PATCH"])
def update_project_status(status_id):
    data = payload()
    return update_row(svc_project_status, status_id, data.get("status_name"), data.get("status_priority"))


@project_status_bp.route("/<int:status_id>", methods=["DELETE"])
def delete_project_status(status_id):
    return delete_row(svc_project_status, status_id)


project_type_bp = Blueprint("project_type", __name__, url_prefix="/api/project_type")


def svc_project_type():
    return ProjectTypeService(g.db)


@project_type_bp.route("/", methods=["GET"])
def list_project_type():
    return list_rows(svc_project_type)


@project_type_bp.route("/<int:type_id>", methods=["GET"])
def get_project_type(type_id):
    return get_row(svc_project_type, type_id)


@project_type_bp.route("/", methods=["POST"])
def create_project_type():
    data = payload()
    return create_row(svc_project_type, data.get("type_name"), data.get("type_description"))


@project_type_bp.route("/<int:type_id>", methods=["PUT", "PATCH"])
def update_project_type(type_id):
    data = payload()
    return update_row(svc_project_type, type_id, data.get("type_name"), data.get("type_description"))


@project_type_bp.route("/<int:type_id>", methods=["DELETE"])
def delete_project_type(type_id):
    return delete_row(svc_project_type, type_id)


PROJECT_CATALOG_META_BLUEPRINTS = [
    priority_list_bp,
    project_archive_bp,
    project_status_bp,
    project_type_bp,
]
