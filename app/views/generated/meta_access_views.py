from flask import Blueprint, g

from services.generated_services import (
    PermissionGroupService,
    PermissionService,
    RolePermissionMapService,
    RolePermissionsService,
    RoleService,
)
from views.generated.common import (
    create_row,
    delete_row,
    get_row,
    list_rows,
    payload,
    update_row,
)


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


ACCESS_META_BLUEPRINTS = [
    permission_bp,
    permission_group_bp,
    role_bp,
    role_permission_map_bp,
    role_permissions_bp,
]
