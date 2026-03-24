from flask import Blueprint, g

from services.generated_services import CostEstimateItemService, CostEstimateService
from views.generated.common import (
    create_row,
    delete_row,
    get_row,
    list_rows,
    payload,
    update_row,
)


cost_estimate_bp = Blueprint("cost_estimate", __name__, url_prefix="/api/cost_estimate")


def svc_cost_estimate():
    return CostEstimateService(g.db)


@cost_estimate_bp.route("/", methods=["GET"])
def list_cost_estimate():
    return list_rows(svc_cost_estimate)


@cost_estimate_bp.route("/<int:cost_estimate_id>", methods=["GET"])
def get_cost_estimate(cost_estimate_id):
    return get_row(svc_cost_estimate, cost_estimate_id)


@cost_estimate_bp.route("/", methods=["POST"])
def create_cost_estimate():
    data = payload()
    return create_row(
        svc_cost_estimate,
        data.get("total_amount"),
        data.get("currency"),
        data.get("net_amount"),
        data.get("operating_cost"),
        data.get("admin_cost"),
        data.get("business_expenses"),
        data.get("overhead_percent"),
        data.get("overhead_amount"),
        data.get("markup_percent"),
        data.get("markup_amount"),
        data.get("notes"),
        data.get("created_at"),
        data.get("updated_at"),
        data.get("created_by"),
        data.get("updated_by"),
    )


@cost_estimate_bp.route("/<int:cost_estimate_id>", methods=["PUT", "PATCH"])
def update_cost_estimate(cost_estimate_id):
    data = payload()
    return update_row(
        svc_cost_estimate,
        cost_estimate_id,
        data.get("total_amount"),
        data.get("currency"),
        data.get("net_amount"),
        data.get("operating_cost"),
        data.get("admin_cost"),
        data.get("business_expenses"),
        data.get("overhead_percent"),
        data.get("overhead_amount"),
        data.get("markup_percent"),
        data.get("markup_amount"),
        data.get("notes"),
        data.get("created_at"),
        data.get("updated_at"),
        data.get("created_by"),
        data.get("updated_by"),
    )


@cost_estimate_bp.route("/<int:cost_estimate_id>", methods=["DELETE"])
def delete_cost_estimate(cost_estimate_id):
    return delete_row(svc_cost_estimate, cost_estimate_id)


cost_estimate_item_bp = Blueprint("cost_estimate_item", __name__, url_prefix="/api/cost_estimate_item")


def svc_cost_estimate_item():
    return CostEstimateItemService(g.db)


@cost_estimate_item_bp.route("/", methods=["GET"])
def list_cost_estimate_item():
    return list_rows(svc_cost_estimate_item)


@cost_estimate_item_bp.route("/<int:cost_estimate_item_id>", methods=["GET"])
def get_cost_estimate_item(cost_estimate_item_id):
    return get_row(svc_cost_estimate_item, cost_estimate_item_id)


@cost_estimate_item_bp.route("/", methods=["POST"])
def create_cost_estimate_item():
    data = payload()
    return create_row(
        svc_cost_estimate_item,
        data.get("cost_estimate_id"),
        data.get("item_name"),
        data.get("item_description"),
        data.get("item_category"),
        data.get("unit"),
        data.get("quantity"),
        data.get("unit_cost"),
        data.get("line_total"),
    )


@cost_estimate_item_bp.route("/<int:cost_estimate_item_id>", methods=["PUT", "PATCH"])
def update_cost_estimate_item(cost_estimate_item_id):
    data = payload()
    return update_row(
        svc_cost_estimate_item,
        cost_estimate_item_id,
        data.get("cost_estimate_id"),
        data.get("item_name"),
        data.get("item_description"),
        data.get("item_category"),
        data.get("unit"),
        data.get("quantity"),
        data.get("unit_cost"),
        data.get("line_total"),
    )


@cost_estimate_item_bp.route("/<int:cost_estimate_item_id>", methods=["DELETE"])
def delete_cost_estimate_item(cost_estimate_item_id):
    return delete_row(svc_cost_estimate_item, cost_estimate_item_id)


COMMERCIAL_COST_BLUEPRINTS = [
    cost_estimate_bp,
    cost_estimate_item_bp,
]
