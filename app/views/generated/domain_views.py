<<<<<<< Updated upstream
from views.generated.domain_commercial_views import (
    COMMERCIAL_DOMAIN_BLUEPRINTS,
=======
from flask import Blueprint, g

from services.generated_services import (
    CostEstimateItemService,
    CostEstimateService,
    CustomerBusinessesService,
    CustomerTypesService,
    CustomersService,
    IssueItemService,
    IssuesService,
    SchematicsService,
    SiteService,
    SiteTypesService,
)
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


issue_item_bp = Blueprint("issue_item", __name__, url_prefix="/api/issue_item")


def svc_issue_item():
    return IssueItemService(g.db)


@issue_item_bp.route("/", methods=["GET"])
def list_issue_item():
    return list_rows(svc_issue_item)


@issue_item_bp.route("/<int:issue_item_id>", methods=["GET"])
def get_issue_item(issue_item_id):
    return get_row(svc_issue_item, issue_item_id)


@issue_item_bp.route("/", methods=["POST"])
def create_issue_item():
    data = payload()
    return create_row(
        svc_issue_item,
        data.get("issue_id"),
        data.get("item_title"),
        data.get("item_description"),
        data.get("category"),
        data.get("item_status"),
        data.get("assigned_to"),
        data.get("assigned_date"),
        data.get("completed_date"),
        data.get("priority"),
        data.get("estimated_hours"),
        data.get("actual_hours"),
        data.get("created_at"),
        data.get("updated_at"),
        data.get("created_by"),
        data.get("updated_by"),
    )


@issue_item_bp.route("/<int:issue_item_id>", methods=["PUT", "PATCH"])
def update_issue_item(issue_item_id):
    data = payload()
    return update_row(
        svc_issue_item,
        issue_item_id,
        data.get("issue_id"),
        data.get("item_title"),
        data.get("item_description"),
        data.get("category"),
        data.get("item_status"),
        data.get("assigned_to"),
        data.get("assigned_date"),
        data.get("completed_date"),
        data.get("priority"),
        data.get("estimated_hours"),
        data.get("actual_hours"),
        data.get("created_at"),
        data.get("updated_at"),
        data.get("created_by"),
        data.get("updated_by"),
    )


@issue_item_bp.route("/<int:issue_item_id>", methods=["DELETE"])
def delete_issue_item(issue_item_id):
    return delete_row(svc_issue_item, issue_item_id)


issues_bp = Blueprint("issues", __name__, url_prefix="/api/issues")


def svc_issues():
    return IssuesService(g.db)


@issues_bp.route("/", methods=["GET"])
def list_issues():
    return list_rows(svc_issues)


@issues_bp.route("/<int:issue_id>", methods=["GET"])
def get_issues(issue_id):
    return get_row(svc_issues, issue_id)


@issues_bp.route("/", methods=["POST"])
def create_issues():
    data = payload()
    return create_row(
        svc_issues,
        data.get("issue_title"),
        data.get("issue_description"),
        data.get("issue_date"),
        data.get("issue_owner"),
        data.get("issue_status"),
        data.get("issue_calendar"),
    )


@issues_bp.route("/<int:issue_id>", methods=["PUT", "PATCH"])
def update_issues(issue_id):
    data = payload()
    return update_row(
        svc_issues,
        issue_id,
        data.get("issue_title"),
        data.get("issue_description"),
        data.get("issue_date"),
        data.get("issue_owner"),
        data.get("issue_status"),
        data.get("issue_calendar"),
    )


@issues_bp.route("/<int:issue_id>", methods=["DELETE"])
def delete_issues(issue_id):
    return delete_row(svc_issues, issue_id)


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


DOMAIN_GENERATED_BLUEPRINTS = [
>>>>>>> Stashed changes
    cost_estimate_bp,
    cost_estimate_item_bp,
    customer_businesses_bp,
    customer_types_bp,
    customers_bp,
<<<<<<< Updated upstream
)
from views.generated.domain_operational_views import (
    OPERATIONAL_DOMAIN_BLUEPRINTS,
=======
>>>>>>> Stashed changes
    issue_item_bp,
    issues_bp,
    schematics_bp,
    site_bp,
    site_types_bp,
<<<<<<< Updated upstream
)


DOMAIN_GENERATED_BLUEPRINTS = COMMERCIAL_DOMAIN_BLUEPRINTS + OPERATIONAL_DOMAIN_BLUEPRINTS
=======
]
>>>>>>> Stashed changes
