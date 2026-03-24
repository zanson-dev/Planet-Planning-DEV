<<<<<<< Updated upstream
from views.generated.core_area_views import (
    AREA_CORE_BLUEPRINTS,
    area_bp,
    area_types_bp,
    svc_area,
    svc_area_types,
)
from views.generated.core_budget_views import (
    BUDGET_CORE_BLUEPRINTS,
    budget_archive_bp,
    budget_bp,
    budget_item_bp,
    svc_budget,
    svc_budget_archive,
    svc_budget_item,
)
from views.generated.core_platform_views import (
    PLATFORM_CORE_BLUEPRINTS,
    auth_tokens_bp,
=======
from flask import Blueprint, g

from services.generated_services import (
    AreaService,
    AreaTypesService,
    AuthTokensService,
    BudgetArchiveService,
    BudgetItemService,
    BudgetService,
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


area_bp = Blueprint("area", __name__, url_prefix="/api/area")


def svc_area():
    return AreaService(g.db)


@area_bp.route("/", methods=["GET"])
def list_area():
    return list_rows(svc_area)


@area_bp.route("/<int:area_id>", methods=["GET"])
def get_area(area_id):
    return get_row(svc_area, area_id)


@area_bp.route("/", methods=["POST"])
def create_area():
    data = payload()
    return create_row(
        svc_area,
        data.get("area_name"),
        data.get("area_type_id"),
        data.get("region"),
        data.get("country"),
        data.get("postal_code"),
        data.get("latitude"),
        data.get("longitude"),
    )


@area_bp.route("/<int:area_id>", methods=["PUT", "PATCH"])
def update_area(area_id):
    data = payload()
    return update_row(
        svc_area,
        area_id,
        data.get("area_name"),
        data.get("area_type_id"),
        data.get("region"),
        data.get("country"),
        data.get("postal_code"),
        data.get("latitude"),
        data.get("longitude"),
    )


@area_bp.route("/<int:area_id>", methods=["DELETE"])
def delete_area(area_id):
    return delete_row(svc_area, area_id)


area_types_bp = Blueprint("area_types", __name__, url_prefix="/api/area_types")


def svc_area_types():
    return AreaTypesService(g.db)


@area_types_bp.route("/", methods=["GET"])
def list_area_types():
    return list_rows(svc_area_types)


@area_types_bp.route("/<int:area_type_id>", methods=["GET"])
def get_area_types(area_type_id):
    return get_row(svc_area_types, area_type_id)


@area_types_bp.route("/", methods=["POST"])
def create_area_types():
    data = payload()
    return create_row(svc_area_types, data.get("area_type"))


@area_types_bp.route("/<int:area_type_id>", methods=["PUT", "PATCH"])
def update_area_types(area_type_id):
    data = payload()
    return update_row(svc_area_types, area_type_id, data.get("area_type"))


@area_types_bp.route("/<int:area_type_id>", methods=["DELETE"])
def delete_area_types(area_type_id):
    return delete_row(svc_area_types, area_type_id)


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


budget_bp = Blueprint("budget", __name__, url_prefix="/api/budget")


def svc_budget():
    return BudgetService(g.db)


@budget_bp.route("/", methods=["GET"])
def list_budget():
    return list_rows(svc_budget)


@budget_bp.route("/<int:budget_id>", methods=["GET"])
def get_budget(budget_id):
    return get_row(svc_budget, budget_id)


@budget_bp.route("/", methods=["POST"])
def create_budget():
    data = payload()
    return create_row(
        svc_budget,
        data.get("total_amount"),
        data.get("currency"),
        data.get("expected_revenue"),
        data.get("expected_profit"),
        data.get("fixed_costs"),
        data.get("variable_costs"),
        data.get("notes"),
        data.get("created_at"),
        data.get("updated_at"),
        data.get("created_by"),
        data.get("updated_by"),
    )


@budget_bp.route("/<int:budget_id>", methods=["PUT", "PATCH"])
def update_budget(budget_id):
    data = payload()
    return update_row(
        svc_budget,
        budget_id,
        data.get("total_amount"),
        data.get("currency"),
        data.get("expected_revenue"),
        data.get("expected_profit"),
        data.get("fixed_costs"),
        data.get("variable_costs"),
        data.get("notes"),
        data.get("created_at"),
        data.get("updated_at"),
        data.get("created_by"),
        data.get("updated_by"),
    )


@budget_bp.route("/<int:budget_id>", methods=["DELETE"])
def delete_budget(budget_id):
    return delete_row(svc_budget, budget_id)


budget_archive_bp = Blueprint("budget_archive", __name__, url_prefix="/api/budget_archive")


def svc_budget_archive():
    return BudgetArchiveService(g.db)


@budget_archive_bp.route("/", methods=["GET"])
def list_budget_archive():
    return list_rows(svc_budget_archive)


@budget_archive_bp.route("/<int:budget_archive_id>", methods=["GET"])
def get_budget_archive(budget_archive_id):
    return get_row(svc_budget_archive, budget_archive_id)


@budget_archive_bp.route("/", methods=["POST"])
def create_budget_archive():
    data = payload()
    return create_row(
        svc_budget_archive,
        data.get("source_budget_id"),
        data.get("name"),
        data.get("description"),
        data.get("version"),
        data.get("total_amount"),
        data.get("currency"),
        data.get("expected_revenue"),
        data.get("expected_profit"),
        data.get("fixed_costs"),
        data.get("variable_costs"),
        data.get("notes"),
        data.get("archived_at"),
        data.get("archived_by"),
    )


@budget_archive_bp.route("/<int:budget_archive_id>", methods=["PUT", "PATCH"])
def update_budget_archive(budget_archive_id):
    data = payload()
    return update_row(
        svc_budget_archive,
        budget_archive_id,
        data.get("source_budget_id"),
        data.get("name"),
        data.get("description"),
        data.get("version"),
        data.get("total_amount"),
        data.get("currency"),
        data.get("expected_revenue"),
        data.get("expected_profit"),
        data.get("fixed_costs"),
        data.get("variable_costs"),
        data.get("notes"),
        data.get("archived_at"),
        data.get("archived_by"),
    )


@budget_archive_bp.route("/<int:budget_archive_id>", methods=["DELETE"])
def delete_budget_archive(budget_archive_id):
    return delete_row(svc_budget_archive, budget_archive_id)


budget_item_bp = Blueprint("budget_item", __name__, url_prefix="/api/budget_item")


def svc_budget_item():
    return BudgetItemService(g.db)


@budget_item_bp.route("/", methods=["GET"])
def list_budget_item():
    return list_rows(svc_budget_item)


@budget_item_bp.route("/<int:budget_item_id>", methods=["GET"])
def get_budget_item(budget_item_id):
    return get_row(svc_budget_item, budget_item_id)


@budget_item_bp.route("/", methods=["POST"])
def create_budget_item():
    data = payload()
    return create_row(
        svc_budget_item,
        data.get("budget_id"),
        data.get("description"),
        data.get("unit_cost"),
        data.get("line_total"),
        data.get("budget_category_id"),
    )


@budget_item_bp.route("/<int:budget_item_id>", methods=["PUT", "PATCH"])
def update_budget_item(budget_item_id):
    data = payload()
    return update_row(
        svc_budget_item,
        budget_item_id,
        data.get("budget_id"),
        data.get("description"),
        data.get("unit_cost"),
        data.get("line_total"),
        data.get("budget_category_id"),
    )


@budget_item_bp.route("/<int:budget_item_id>", methods=["DELETE"])
def delete_budget_item(budget_item_id):
    return delete_row(svc_budget_item, budget_item_id)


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


CORE_GENERATED_BLUEPRINTS = [
    area_bp,
    area_types_bp,
    auth_tokens_bp,
    budget_bp,
    budget_archive_bp,
    budget_item_bp,
>>>>>>> Stashed changes
    cache_bp,
    calendar_bp,
    calendar_types_bp,
    color_bp,
<<<<<<< Updated upstream
    svc_auth_tokens,
    svc_cache,
    svc_calendar,
    svc_calendar_types,
    svc_color,
)


CORE_GENERATED_BLUEPRINTS = AREA_CORE_BLUEPRINTS + BUDGET_CORE_BLUEPRINTS + PLATFORM_CORE_BLUEPRINTS
=======
]
>>>>>>> Stashed changes
