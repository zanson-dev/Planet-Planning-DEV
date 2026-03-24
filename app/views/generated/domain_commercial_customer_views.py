from flask import Blueprint, g

from services.generated_services import CustomerBusinessesService, CustomerTypesService, CustomersService
from views.generated.common import (
    create_row,
    delete_row,
    get_row,
    list_rows,
    payload,
    update_row,
)


customer_businesses_bp = Blueprint("customer_businesses", __name__, url_prefix="/api/customer_businesses")


def svc_customer_businesses():
    return CustomerBusinessesService(g.db)


@customer_businesses_bp.route("/", methods=["GET"])
def list_customer_businesses():
    return list_rows(svc_customer_businesses)


@customer_businesses_bp.route("/<int:business_id>", methods=["GET"])
def get_customer_businesses(business_id):
    return get_row(svc_customer_businesses, business_id)


@customer_businesses_bp.route("/", methods=["POST"])
def create_customer_businesses():
    data = payload()
    return create_row(
        svc_customer_businesses,
        data.get("business_name"),
        data.get("business_status"),
        data.get("area_id"),
        data.get("site_id"),
        data.get("create_date"),
    )


@customer_businesses_bp.route("/<int:business_id>", methods=["PUT", "PATCH"])
def update_customer_businesses(business_id):
    data = payload()
    return update_row(
        svc_customer_businesses,
        business_id,
        data.get("business_name"),
        data.get("business_status"),
        data.get("area_id"),
        data.get("site_id"),
        data.get("create_date"),
    )


@customer_businesses_bp.route("/<int:business_id>", methods=["DELETE"])
def delete_customer_businesses(business_id):
    return delete_row(svc_customer_businesses, business_id)


customer_types_bp = Blueprint("customer_types", __name__, url_prefix="/api/customer_types")


def svc_customer_types():
    return CustomerTypesService(g.db)


@customer_types_bp.route("/", methods=["GET"])
def list_customer_types():
    return list_rows(svc_customer_types)


@customer_types_bp.route("/<int:type_id>", methods=["GET"])
def get_customer_types(type_id):
    return get_row(svc_customer_types, type_id)


@customer_types_bp.route("/", methods=["POST"])
def create_customer_types():
    data = payload()
    return create_row(svc_customer_types, data.get("type_name"))


@customer_types_bp.route("/<int:type_id>", methods=["PUT", "PATCH"])
def update_customer_types(type_id):
    data = payload()
    return update_row(svc_customer_types, type_id, data.get("type_name"))


@customer_types_bp.route("/<int:type_id>", methods=["DELETE"])
def delete_customer_types(type_id):
    return delete_row(svc_customer_types, type_id)


customers_bp = Blueprint("customers", __name__, url_prefix="/api/customers")


def svc_customers():
    return CustomersService(g.db)


@customers_bp.route("/", methods=["GET"])
def list_customers():
    return list_rows(svc_customers)


@customers_bp.route("/<int:customer_id>", methods=["GET"])
def get_customers(customer_id):
    return get_row(svc_customers, customer_id)


@customers_bp.route("/", methods=["POST"])
def create_customers():
    data = payload()
    return create_row(
        svc_customers,
        data.get("fullname"),
        data.get("email_address"),
        data.get("phone_number"),
        data.get("status"),
        data.get("main_contact_id"),
        data.get("business_id"),
        data.get("customer_type_id"),
        data.get("create_date"),
    )


@customers_bp.route("/<int:customer_id>", methods=["PUT", "PATCH"])
def update_customers(customer_id):
    data = payload()
    return update_row(
        svc_customers,
        customer_id,
        data.get("fullname"),
        data.get("email_address"),
        data.get("phone_number"),
        data.get("status"),
        data.get("main_contact_id"),
        data.get("business_id"),
        data.get("customer_type_id"),
        data.get("create_date"),
    )


@customers_bp.route("/<int:customer_id>", methods=["DELETE"])
def delete_customers(customer_id):
    return delete_row(svc_customers, customer_id)


COMMERCIAL_CUSTOMER_BLUEPRINTS = [
    customer_businesses_bp,
    customer_types_bp,
    customers_bp,
]
