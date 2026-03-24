from flask import Blueprint, g

from services.generated_services import SchematicsService, SiteService, SiteTypesService
from views.generated.common import (
    create_row,
    delete_row,
    get_row,
    list_rows,
    payload,
    update_row,
)


schematics_bp = Blueprint("schematics", __name__, url_prefix="/api/schematics")


def svc_schematics():
    return SchematicsService(g.db)


@schematics_bp.route("/", methods=["GET"])
def list_schematics():
    return list_rows(svc_schematics)


@schematics_bp.route("/<int:schematics_id>", methods=["GET"])
def get_schematics(schematics_id):
    return get_row(svc_schematics, schematics_id)


@schematics_bp.route("/", methods=["POST"])
def create_schematics():
    data = payload()
    return create_row(
        svc_schematics,
        data.get("schematics_path"),
        data.get("schematics_notes"),
        data.get("schematics_create_date"),
        data.get("schematics_update_date"),
        data.get("schematics_uploaded_by"),
        data.get("schematics_modified_by"),
        data.get("schematics_owner"),
        data.get("schematics_customer"),
        data.get("schematics_validated"),
        data.get("schematics_validated_by"),
        data.get("schematics_validated_date"),
    )


@schematics_bp.route("/<int:schematics_id>", methods=["PUT", "PATCH"])
def update_schematics(schematics_id):
    data = payload()
    return update_row(
        svc_schematics,
        schematics_id,
        data.get("schematics_path"),
        data.get("schematics_notes"),
        data.get("schematics_create_date"),
        data.get("schematics_update_date"),
        data.get("schematics_uploaded_by"),
        data.get("schematics_modified_by"),
        data.get("schematics_owner"),
        data.get("schematics_customer"),
        data.get("schematics_validated"),
        data.get("schematics_validated_by"),
        data.get("schematics_validated_date"),
    )


@schematics_bp.route("/<int:schematics_id>", methods=["DELETE"])
def delete_schematics(schematics_id):
    return delete_row(svc_schematics, schematics_id)


site_bp = Blueprint("site", __name__, url_prefix="/api/site")


def svc_site():
    return SiteService(g.db)


@site_bp.route("/", methods=["GET"])
def list_site():
    return list_rows(svc_site)


@site_bp.route("/<int:site_id>", methods=["GET"])
def get_site(site_id):
    return get_row(svc_site, site_id)


@site_bp.route("/", methods=["POST"])
def create_site():
    data = payload()
    return create_row(
        svc_site,
        data.get("site_type"),
        data.get("scale"),
        data.get("special_alerts"),
        data.get("entrepreneur"),
        data.get("site_manager"),
        data.get("site_office"),
        data.get("entrance_key_required"),
        data.get("cevilians_on_sie"),
        data.get("personel_on_site"),
        data.get("courses_required"),
        data.get("ID06_required"),
        data.get("enlistment_on_site"),
        data.get("special_equipment_required"),
        data.get("free_field_1"),
        data.get("free_field_2"),
        data.get("free_field_3"),
        data.get("free_field_4"),
        data.get("free_field_5"),
        data.get("create_date"),
        data.get("updated_at"),
        data.get("created_by"),
        data.get("updated_by"),
    )


@site_bp.route("/<int:site_id>", methods=["PUT", "PATCH"])
def update_site(site_id):
    data = payload()
    return update_row(
        svc_site,
        site_id,
        data.get("site_type"),
        data.get("scale"),
        data.get("special_alerts"),
        data.get("entrepreneur"),
        data.get("site_manager"),
        data.get("site_office"),
        data.get("entrance_key_required"),
        data.get("cevilians_on_sie"),
        data.get("personel_on_site"),
        data.get("courses_required"),
        data.get("ID06_required"),
        data.get("enlistment_on_site"),
        data.get("special_equipment_required"),
        data.get("free_field_1"),
        data.get("free_field_2"),
        data.get("free_field_3"),
        data.get("free_field_4"),
        data.get("free_field_5"),
        data.get("create_date"),
        data.get("updated_at"),
        data.get("created_by"),
        data.get("updated_by"),
    )


@site_bp.route("/<int:site_id>", methods=["DELETE"])
def delete_site(site_id):
    return delete_row(svc_site, site_id)


site_types_bp = Blueprint("site_types", __name__, url_prefix="/api/site_types")


def svc_site_types():
    return SiteTypesService(g.db)


@site_types_bp.route("/", methods=["GET"])
def list_site_types():
    return list_rows(svc_site_types)


@site_types_bp.route("/<int:type_id>", methods=["GET"])
def get_site_types(type_id):
    return get_row(svc_site_types, type_id)


@site_types_bp.route("/", methods=["POST"])
def create_site_types():
    data = payload()
    return create_row(svc_site_types, data.get("type_name"))


@site_types_bp.route("/<int:type_id>", methods=["PUT", "PATCH"])
def update_site_types(type_id):
    data = payload()
    return update_row(svc_site_types, type_id, data.get("type_name"))


@site_types_bp.route("/<int:type_id>", methods=["DELETE"])
def delete_site_types(type_id):
    return delete_row(svc_site_types, type_id)


OPERATIONAL_SITE_BLUEPRINTS = [
    schematics_bp,
    site_bp,
    site_types_bp,
]
