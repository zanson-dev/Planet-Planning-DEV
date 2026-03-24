from flask import Blueprint, g

from services.generated_services import TeamService, UserRoleMapService, UserService
from views.generated.common import (
    create_row,
    delete_row,
    get_row,
    list_rows,
    payload,
    update_row,
)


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


IDENTITY_META_BLUEPRINTS = [
    team_api_bp,
    user_bp,
    user_role_map_bp,
]
