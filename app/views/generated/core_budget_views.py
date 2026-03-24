from flask import Blueprint, g

from services.generated_services import BudgetArchiveService, BudgetItemService, BudgetService
from views.generated.common import (
    create_row,
    delete_row,
    get_row,
    list_rows,
    payload,
    update_row,
)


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


BUDGET_CORE_BLUEPRINTS = [
    budget_bp,
    budget_archive_bp,
    budget_item_bp,
]
