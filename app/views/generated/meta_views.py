<<<<<<< Updated upstream
from views.generated.meta_access_views import (
    ACCESS_META_BLUEPRINTS,
    permission_bp,
    permission_group_bp,
    role_bp,
    role_permission_map_bp,
    role_permissions_bp,
)
from views.generated.meta_identity_views import (
    IDENTITY_META_BLUEPRINTS,
    team_api_bp,
    user_bp,
    user_role_map_bp,
)
from views.generated.meta_project_views import (
    PROJECT_META_BLUEPRINTS,
=======
from flask import Blueprint, g

from services.generated_services import (
    PermissionGroupService,
    PermissionService,
    PriorityListService,
    ProjectArchiveService,
    ProjectService,
    ProjectStatusService,
    ProjectTypeService,
    RolePermissionMapService,
    RolePermissionsService,
    RoleService,
    TeamService,
    UserRoleMapService,
    UserService,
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


permission_bp = Blueprint("permission", __name__, url_prefix="/api/permission")


def svc_permission():
    return PermissionService(g.db)


@permission_bp.route("/", methods=["GET"])
def list_permission():
    return list_rows(svc_permission)


@permission_bp.route("/<int:permission_id>", methods=["GET"])
def get_permission(permission_id):
    return get_row(svc_permission, permission_id)


@permission_bp.route("/", methods=["POST"])
def create_permission():
    data = payload()
    return create_row(
        svc_permission,
        data.get("permission_name"),
        data.get("permission_description"),
        data.get("group_id"),
    )


@permission_bp.route("/<int:permission_id>", methods=["PUT", "PATCH"])
def update_permission(permission_id):
    data = payload()
    return update_row(
        svc_permission,
        permission_id,
        data.get("permission_name"),
        data.get("permission_description"),
        data.get("group_id"),
    )


@permission_bp.route("/<int:permission_id>", methods=["DELETE"])
def delete_permission(permission_id):
    return delete_row(svc_permission, permission_id)


permission_group_bp = Blueprint("permission_group", __name__, url_prefix="/api/permission_group")


def svc_permission_group():
    return PermissionGroupService(g.db)


@permission_group_bp.route("/", methods=["GET"])
def list_permission_group():
    return list_rows(svc_permission_group)


@permission_group_bp.route("/<int:group_id>", methods=["GET"])
def get_permission_group(group_id):
    return get_row(svc_permission_group, group_id)


@permission_group_bp.route("/", methods=["POST"])
def create_permission_group():
    data = payload()
    return create_row(
        svc_permission_group,
        data.get("group_name"),
        data.get("group_description"),
    )


@permission_group_bp.route("/<int:group_id>", methods=["PUT", "PATCH"])
def update_permission_group(group_id):
    data = payload()
    return update_row(
        svc_permission_group,
        group_id,
        data.get("group_name"),
        data.get("group_description"),
    )


@permission_group_bp.route("/<int:group_id>", methods=["DELETE"])
def delete_permission_group(group_id):
    return delete_row(svc_permission_group, group_id)


role_bp = Blueprint("role", __name__, url_prefix="/api/role")


def svc_role():
    return RoleService(g.db)


@role_bp.route("/", methods=["GET"])
def list_role():
    return list_rows(svc_role)


@role_bp.route("/<int:role_id>", methods=["GET"])
def get_role(role_id):
    return get_row(svc_role, role_id)


@role_bp.route("/", methods=["POST"])
def create_role():
    data = payload()
    return create_row(svc_role, data.get("role_name"), data.get("role_description"))


@role_bp.route("/<int:role_id>", methods=["PUT", "PATCH"])
def update_role(role_id):
    data = payload()
    return update_row(svc_role, role_id, data.get("role_name"), data.get("role_description"))


@role_bp.route("/<int:role_id>", methods=["DELETE"])
def delete_role(role_id):
    return delete_row(svc_role, role_id)


role_permission_map_bp = Blueprint("role_permission_map", __name__, url_prefix="/api/role_permission_map")


def svc_role_permission_map():
    return RolePermissionMapService(g.db)


@role_permission_map_bp.route("/", methods=["GET"])
def list_role_permission_map():
    return list_rows(svc_role_permission_map)


@role_permission_map_bp.route("/<int:rpm_id>", methods=["GET"])
def get_role_permission_map(rpm_id):
    return get_row(svc_role_permission_map, rpm_id)


@role_permission_map_bp.route("/", methods=["POST"])
def create_role_permission_map():
    data = payload()
    return create_row(svc_role_permission_map, data.get("role_id"), data.get("permission_id"))


@role_permission_map_bp.route("/<int:rpm_id>", methods=["PUT", "PATCH"])
def update_role_permission_map(rpm_id):
    data = payload()
    return update_row(svc_role_permission_map, rpm_id, data.get("role_id"), data.get("permission_id"))


@role_permission_map_bp.route("/<int:rpm_id>", methods=["DELETE"])
def delete_role_permission_map(rpm_id):
    return delete_row(svc_role_permission_map, rpm_id)


role_permissions_bp = Blueprint("role_permissions", __name__, url_prefix="/api/role_permissions")


def svc_role_permissions():
    return RolePermissionsService(g.db)


@role_permissions_bp.route("/", methods=["GET"])
def list_role_permissions():
    return list_rows(svc_role_permissions)


@role_permissions_bp.route("/<int:permission_id>", methods=["GET"])
def get_role_permissions(permission_id):
    return get_row(svc_role_permissions, permission_id)


@role_permissions_bp.route("/", methods=["POST"])
def create_role_permissions():
    data = payload()
    return create_row(
        svc_role_permissions,
        data.get("permission_name"),
        data.get("permission_level"),
        data.get("permission_description"),
    )


@role_permissions_bp.route("/<int:permission_id>", methods=["PUT", "PATCH"])
def update_role_permissions(permission_id):
    data = payload()
    return update_row(
        svc_role_permissions,
        permission_id,
        data.get("permission_name"),
        data.get("permission_level"),
        data.get("permission_description"),
    )


@role_permissions_bp.route("/<int:permission_id>", methods=["DELETE"])
def delete_role_permissions(permission_id):
    return delete_row(svc_role_permissions, permission_id)


team_api_bp = Blueprint("team_api", __name__, url_prefix="/api/team")


def svc_team():
    return TeamService(g.db)


@team_api_bp.route("/", methods=["GET"])
def list_team():
    return list_rows(svc_team)


@team_api_bp.route("/<int:team_id>", methods=["GET"])
def get_team(team_id):
    return get_row(svc_team, team_id)


@team_api_bp.route("/", methods=["POST"])
def create_team():
    data = payload()
    return create_row(
        svc_team,
        data.get("team_name"),
        data.get("created_date"),
        data.get("description"),
        data.get("area_id"),
    )


@team_api_bp.route("/<int:team_id>", methods=["PUT", "PATCH"])
def update_team(team_id):
    data = payload()
    return update_row(
        svc_team,
        team_id,
        data.get("team_name"),
        data.get("created_date"),
        data.get("description"),
        data.get("area_id"),
    )


@team_api_bp.route("/<int:team_id>", methods=["DELETE"])
def delete_team(team_id):
    return delete_row(svc_team, team_id)


user_bp = Blueprint("user", __name__, url_prefix="/api/user")


def svc_user():
    return UserService(g.db)


@user_bp.route("/", methods=["GET"])
def list_user():
    return list_rows(svc_user)


@user_bp.route("/<int:user_id>", methods=["GET"])
def get_user(user_id):
    return get_row(svc_user, user_id)


@user_bp.route("/", methods=["POST"])
def create_user():
    data = payload()
    return create_row(
        svc_user,
        data.get("username"),
        data.get("password"),
        data.get("email_address"),
        data.get("created_at"),
        data.get("team_id"),
        data.get("is_auth"),
        data.get("auth_date"),
        data.get("auth_token_id"),
    )


@user_bp.route("/<int:user_id>", methods=["PUT", "PATCH"])
def update_user(user_id):
    data = payload()
    return update_row(
        svc_user,
        user_id,
        data.get("username"),
        data.get("password"),
        data.get("email_address"),
        data.get("created_at"),
        data.get("team_id"),
        data.get("is_auth"),
        data.get("auth_date"),
        data.get("auth_token_id"),
    )


@user_bp.route("/<int:user_id>", methods=["DELETE"])
def delete_user(user_id):
    return delete_row(svc_user, user_id)


user_role_map_bp = Blueprint("user_role_map", __name__, url_prefix="/api/user_role_map")


def svc_user_role_map():
    return UserRoleMapService(g.db)


@user_role_map_bp.route("/", methods=["GET"])
def list_user_role_map():
    return list_rows(svc_user_role_map)


@user_role_map_bp.route("/<int:urm_id>", methods=["GET"])
def get_user_role_map(urm_id):
    return get_row(svc_user_role_map, urm_id)


@user_role_map_bp.route("/", methods=["POST"])
def create_user_role_map():
    data = payload()
    return create_row(svc_user_role_map, data.get("user_id"), data.get("role_id"))


@user_role_map_bp.route("/<int:urm_id>", methods=["PUT", "PATCH"])
def update_user_role_map(urm_id):
    data = payload()
    return update_row(svc_user_role_map, urm_id, data.get("user_id"), data.get("role_id"))


@user_role_map_bp.route("/<int:urm_id>", methods=["DELETE"])
def delete_user_role_map(urm_id):
    return delete_row(svc_user_role_map, urm_id)


META_GENERATED_BLUEPRINTS = [
>>>>>>> Stashed changes
    priority_list_bp,
    project_api_bp,
    project_archive_bp,
    project_status_bp,
    project_type_bp,
<<<<<<< Updated upstream
)


META_GENERATED_BLUEPRINTS = PROJECT_META_BLUEPRINTS + ACCESS_META_BLUEPRINTS + IDENTITY_META_BLUEPRINTS
=======
    permission_bp,
    permission_group_bp,
    role_bp,
    role_permission_map_bp,
    role_permissions_bp,
    team_api_bp,
    user_bp,
    user_role_map_bp,
]
>>>>>>> Stashed changes
