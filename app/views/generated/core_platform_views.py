from flask import Blueprint, g

from services.generated_services import (
    AuthTokensService,
    CacheService,
    CalendarService,
    CalendarTypesService,
    ColorService,
)
from views.generated.common import (
    create_row,
    delete_row,
    get_row,
    list_rows,
    payload,
    update_row,
)


auth_tokens_bp = Blueprint("auth_tokens", __name__, url_prefix="/api/auth_tokens")


def svc_auth_tokens():
    return AuthTokensService(g.db)


@auth_tokens_bp.route("/", methods=["GET"])
def list_auth_tokens():
    return list_rows(svc_auth_tokens)


@auth_tokens_bp.route("/<int:id>", methods=["GET"])
def get_auth_tokens(id):
    return get_row(svc_auth_tokens, id)


@auth_tokens_bp.route("/", methods=["POST"])
def create_auth_tokens():
    data = payload()
    return create_row(
        svc_auth_tokens,
        data.get("user_id"),
        data.get("token"),
        data.get("expires_at"),
        data.get("created_at"),
    )


@auth_tokens_bp.route("/<int:id>", methods=["PUT", "PATCH"])
def update_auth_tokens(id):
    data = payload()
    return update_row(
        svc_auth_tokens,
        id,
        data.get("user_id"),
        data.get("token"),
        data.get("expires_at"),
        data.get("created_at"),
    )


@auth_tokens_bp.route("/<int:id>", methods=["DELETE"])
def delete_auth_tokens(id):
    return delete_row(svc_auth_tokens, id)


cache_bp = Blueprint("cache", __name__, url_prefix="/api/cache")


def svc_cache():
    return CacheService(g.db)


@cache_bp.route("/", methods=["GET"])
def list_cache():
    return list_rows(svc_cache)


@cache_bp.route("/<key>", methods=["GET"])
def get_cache(key):
    return get_row(svc_cache, key)


@cache_bp.route("/", methods=["POST"])
def create_cache():
    data = payload()
    return create_row(svc_cache, data.get("value"), data.get("expires"))


@cache_bp.route("/<key>", methods=["PUT", "PATCH"])
def update_cache(key):
    data = payload()
    return update_row(svc_cache, key, data.get("value"), data.get("expires"))


@cache_bp.route("/<key>", methods=["DELETE"])
def delete_cache(key):
    return delete_row(svc_cache, key)


calendar_bp = Blueprint("calendar", __name__, url_prefix="/api/calendar")


def svc_calendar():
    return CalendarService(g.db)


@calendar_bp.route("/", methods=["GET"])
def list_calendar():
    return list_rows(svc_calendar)


@calendar_bp.route("/<int:calendar_id>", methods=["GET"])
def get_calendar(calendar_id):
    return get_row(svc_calendar, calendar_id)


@calendar_bp.route("/", methods=["POST"])
def create_calendar():
    data = payload()
    return create_row(
        svc_calendar,
        data.get("create_date"),
        data.get("update_date"),
        data.get("calendar_date"),
        data.get("type_id"),
        data.get("updated_by"),
        data.get("created_by"),
    )


@calendar_bp.route("/<int:calendar_id>", methods=["PUT", "PATCH"])
def update_calendar(calendar_id):
    data = payload()
    return update_row(
        svc_calendar,
        calendar_id,
        data.get("create_date"),
        data.get("update_date"),
        data.get("calendar_date"),
        data.get("type_id"),
        data.get("updated_by"),
        data.get("created_by"),
    )


@calendar_bp.route("/<int:calendar_id>", methods=["DELETE"])
def delete_calendar(calendar_id):
    return delete_row(svc_calendar, calendar_id)


calendar_types_bp = Blueprint("calendar_types", __name__, url_prefix="/api/calendar_types")


def svc_calendar_types():
    return CalendarTypesService(g.db)


@calendar_types_bp.route("/", methods=["GET"])
def list_calendar_types():
    return list_rows(svc_calendar_types)


@calendar_types_bp.route("/<int:type_id>", methods=["GET"])
def get_calendar_types(type_id):
    return get_row(svc_calendar_types, type_id)


@calendar_types_bp.route("/", methods=["POST"])
def create_calendar_types():
    data = payload()
    return create_row(
        svc_calendar_types,
        data.get("type_name"),
        data.get("type_description"),
    )


@calendar_types_bp.route("/<int:type_id>", methods=["PUT", "PATCH"])
def update_calendar_types(type_id):
    data = payload()
    return update_row(
        svc_calendar_types,
        type_id,
        data.get("type_name"),
        data.get("type_description"),
    )


@calendar_types_bp.route("/<int:type_id>", methods=["DELETE"])
def delete_calendar_types(type_id):
    return delete_row(svc_calendar_types, type_id)


color_bp = Blueprint("color", __name__, url_prefix="/api/color")


def svc_color():
    return ColorService(g.db)


@color_bp.route("/", methods=["GET"])
def list_color():
    return list_rows(svc_color)


@color_bp.route("/<int:color_id>", methods=["GET"])
def get_color(color_id):
    return get_row(svc_color, color_id)


@color_bp.route("/", methods=["POST"])
def create_color():
    data = payload()
    return create_row(svc_color, data.get("name"), data.get("hex_value"), data.get("category"))


@color_bp.route("/<int:color_id>", methods=["PUT", "PATCH"])
def update_color(color_id):
    data = payload()
    return update_row(svc_color, color_id, data.get("name"), data.get("hex_value"), data.get("category"))


@color_bp.route("/<int:color_id>", methods=["DELETE"])
def delete_color(color_id):
    return delete_row(svc_color, color_id)


PLATFORM_CORE_BLUEPRINTS = [
    auth_tokens_bp,
    cache_bp,
    calendar_bp,
    calendar_types_bp,
    color_bp,
]
