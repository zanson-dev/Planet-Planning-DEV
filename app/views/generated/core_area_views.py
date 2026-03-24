from flask import Blueprint, g

from services.generated_services import AreaService, AreaTypesService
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


AREA_CORE_BLUEPRINTS = [
    area_bp,
    area_types_bp,
]
