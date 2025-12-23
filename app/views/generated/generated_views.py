from flask import Blueprint, request, jsonify, g
from services.generated_services import AreaService, AreaTypesService, AuthTokensService, BudgetService, BudgetArchiveService, BudgetItemService, CacheService, CalendarService, CalendarTypesService, ColorService, CostEstimateService, CostEstimateItemService, CustomerBusinessesService, CustomerTypesService, CustomersService, IssueItemService, IssuesService, PermissionService, PermissionGroupService, PriorityListService, ProjectService, ProjectArchiveService, ProjectStatusService, ProjectTypeService, RoleService, RolePermissionMapService, RolePermissionsService, SchematicsService, SiteService, SiteTypesService, TeamService, UserService, UserRoleMapService

def row_to_dict(row):
    try:
        return dict(row)
    except Exception:
        return row

area_bp = Blueprint('area', __name__, url_prefix='/api/area')

def svc_area():
    return AreaService(g.db)

@area_bp.route('/', methods=['GET'])
def list_area():
    rows = svc_area().all()
    return jsonify([row_to_dict(r) for r in rows])

@area_bp.route('/<int:area_id>', methods=['GET'])
def get_area(area_id):
    row = svc_area().get(area_id)
    if not row:
        return jsonify({'error': 'not found'}), 404
    return jsonify(row_to_dict(row))

@area_bp.route('/', methods=['POST'])
def create_area():
    data = request.get_json() or {}
    new_id = svc_area().create(data.get('area_name'), data.get('area_type_id'), data.get('region'), data.get('country'), data.get('postal_code'), data.get('latitude'), data.get('longitude'))
    created = svc_area().get(new_id)
    return jsonify(row_to_dict(created)), 201

@area_bp.route('/<int:area_id>', methods=['PUT', 'PATCH'])
def update_area(area_id):
    data = request.get_json() or {}
    svc_area().update(area_id, data.get('area_name'), data.get('area_type_id'), data.get('region'), data.get('country'), data.get('postal_code'), data.get('latitude'), data.get('longitude'))
    updated = svc_area().get(area_id)
    return jsonify(row_to_dict(updated))

@area_bp.route('/<int:area_id>', methods=['DELETE'])
def delete_area(area_id):
    svc_area().delete(area_id)
    return jsonify({'deleted': True})

area_types_bp = Blueprint('area_types', __name__, url_prefix='/api/area_types')

def svc_area_types():
    return AreaTypesService(g.db)

@area_types_bp.route('/', methods=['GET'])
def list_area_types():
    rows = svc_area_types().all()
    return jsonify([row_to_dict(r) for r in rows])

@area_types_bp.route('/<int:area_type_id>', methods=['GET'])
def get_area_types(area_type_id):
    row = svc_area_types().get(area_type_id)
    if not row:
        return jsonify({'error': 'not found'}), 404
    return jsonify(row_to_dict(row))

@area_types_bp.route('/', methods=['POST'])
def create_area_types():
    data = request.get_json() or {}
    new_id = svc_area_types().create(data.get('area_type'))
    created = svc_area_types().get(new_id)
    return jsonify(row_to_dict(created)), 201

@area_types_bp.route('/<int:area_type_id>', methods=['PUT', 'PATCH'])
def update_area_types(area_type_id):
    data = request.get_json() or {}
    svc_area_types().update(area_type_id, data.get('area_type'))
    updated = svc_area_types().get(area_type_id)
    return jsonify(row_to_dict(updated))

@area_types_bp.route('/<int:area_type_id>', methods=['DELETE'])
def delete_area_types(area_type_id):
    svc_area_types().delete(area_type_id)
    return jsonify({'deleted': True})

auth_tokens_bp = Blueprint('auth_tokens', __name__, url_prefix='/api/auth_tokens')

def svc_auth_tokens():
    return AuthTokensService(g.db)

@auth_tokens_bp.route('/', methods=['GET'])
def list_auth_tokens():
    rows = svc_auth_tokens().all()
    return jsonify([row_to_dict(r) for r in rows])

@auth_tokens_bp.route('/<int:id>', methods=['GET'])
def get_auth_tokens(id):
    row = svc_auth_tokens().get(id)
    if not row:
        return jsonify({'error': 'not found'}), 404
    return jsonify(row_to_dict(row))

@auth_tokens_bp.route('/', methods=['POST'])
def create_auth_tokens():
    data = request.get_json() or {}
    new_id = svc_auth_tokens().create(data.get('user_id'), data.get('token'), data.get('expires_at'), data.get('created_at'))
    created = svc_auth_tokens().get(new_id)
    return jsonify(row_to_dict(created)), 201

@auth_tokens_bp.route('/<int:id>', methods=['PUT', 'PATCH'])
def update_auth_tokens(id):
    data = request.get_json() or {}
    svc_auth_tokens().update(id, data.get('user_id'), data.get('token'), data.get('expires_at'), data.get('created_at'))
    updated = svc_auth_tokens().get(id)
    return jsonify(row_to_dict(updated))

@auth_tokens_bp.route('/<int:id>', methods=['DELETE'])
def delete_auth_tokens(id):
    svc_auth_tokens().delete(id)
    return jsonify({'deleted': True})

budget_bp = Blueprint('budget', __name__, url_prefix='/api/budget')

def svc_budget():
    return BudgetService(g.db)

@budget_bp.route('/', methods=['GET'])
def list_budget():
    rows = svc_budget().all()
    return jsonify([row_to_dict(r) for r in rows])

@budget_bp.route('/<int:budget_id>', methods=['GET'])
def get_budget(budget_id):
    row = svc_budget().get(budget_id)
    if not row:
        return jsonify({'error': 'not found'}), 404
    return jsonify(row_to_dict(row))

@budget_bp.route('/', methods=['POST'])
def create_budget():
    data = request.get_json() or {}
    new_id = svc_budget().create(data.get('total_amount'), data.get('currency'), data.get('expected_revenue'), data.get('expected_profit'), data.get('fixed_costs'), data.get('variable_costs'), data.get('notes'), data.get('created_at'), data.get('updated_at'), data.get('created_by'), data.get('updated_by'))
    created = svc_budget().get(new_id)
    return jsonify(row_to_dict(created)), 201

@budget_bp.route('/<int:budget_id>', methods=['PUT', 'PATCH'])
def update_budget(budget_id):
    data = request.get_json() or {}
    svc_budget().update(budget_id, data.get('total_amount'), data.get('currency'), data.get('expected_revenue'), data.get('expected_profit'), data.get('fixed_costs'), data.get('variable_costs'), data.get('notes'), data.get('created_at'), data.get('updated_at'), data.get('created_by'), data.get('updated_by'))
    updated = svc_budget().get(budget_id)
    return jsonify(row_to_dict(updated))

@budget_bp.route('/<int:budget_id>', methods=['DELETE'])
def delete_budget(budget_id):
    svc_budget().delete(budget_id)
    return jsonify({'deleted': True})

budget_archive_bp = Blueprint('budget_archive', __name__, url_prefix='/api/budget_archive')

def svc_budget_archive():
    return BudgetArchiveService(g.db)

@budget_archive_bp.route('/', methods=['GET'])
def list_budget_archive():
    rows = svc_budget_archive().all()
    return jsonify([row_to_dict(r) for r in rows])

@budget_archive_bp.route('/<int:budget_archive_id>', methods=['GET'])
def get_budget_archive(budget_archive_id):
    row = svc_budget_archive().get(budget_archive_id)
    if not row:
        return jsonify({'error': 'not found'}), 404
    return jsonify(row_to_dict(row))

@budget_archive_bp.route('/', methods=['POST'])
def create_budget_archive():
    data = request.get_json() or {}
    new_id = svc_budget_archive().create(data.get('source_budget_id'), data.get('name'), data.get('description'), data.get('version'), data.get('total_amount'), data.get('currency'), data.get('expected_revenue'), data.get('expected_profit'), data.get('fixed_costs'), data.get('variable_costs'), data.get('notes'), data.get('archived_at'), data.get('archived_by'))
    created = svc_budget_archive().get(new_id)
    return jsonify(row_to_dict(created)), 201

@budget_archive_bp.route('/<int:budget_archive_id>', methods=['PUT', 'PATCH'])
def update_budget_archive(budget_archive_id):
    data = request.get_json() or {}
    svc_budget_archive().update(budget_archive_id, data.get('source_budget_id'), data.get('name'), data.get('description'), data.get('version'), data.get('total_amount'), data.get('currency'), data.get('expected_revenue'), data.get('expected_profit'), data.get('fixed_costs'), data.get('variable_costs'), data.get('notes'), data.get('archived_at'), data.get('archived_by'))
    updated = svc_budget_archive().get(budget_archive_id)
    return jsonify(row_to_dict(updated))

@budget_archive_bp.route('/<int:budget_archive_id>', methods=['DELETE'])
def delete_budget_archive(budget_archive_id):
    svc_budget_archive().delete(budget_archive_id)
    return jsonify({'deleted': True})

budget_item_bp = Blueprint('budget_item', __name__, url_prefix='/api/budget_item')

def svc_budget_item():
    return BudgetItemService(g.db)

@budget_item_bp.route('/', methods=['GET'])
def list_budget_item():
    rows = svc_budget_item().all()
    return jsonify([row_to_dict(r) for r in rows])

@budget_item_bp.route('/<int:budget_item_id>', methods=['GET'])
def get_budget_item(budget_item_id):
    row = svc_budget_item().get(budget_item_id)
    if not row:
        return jsonify({'error': 'not found'}), 404
    return jsonify(row_to_dict(row))

@budget_item_bp.route('/', methods=['POST'])
def create_budget_item():
    data = request.get_json() or {}
    new_id = svc_budget_item().create(
        data.get('budget_id'),
        data.get('description'),
        data.get('unit_cost'),
        data.get('line_total'),
        data.get('budget_category_id'),
    )
    created = svc_budget_item().get(new_id)
    return jsonify(row_to_dict(created)), 201

@budget_item_bp.route('/<int:budget_item_id>', methods=['PUT', 'PATCH'])
def update_budget_item(budget_item_id):
    data = request.get_json() or {}
    svc_budget_item().update(
        budget_item_id,
        data.get('budget_id'),
        data.get('description'),
        data.get('unit_cost'),
        data.get('line_total'),
        data.get('budget_category_id'),
    )
    updated = svc_budget_item().get(budget_item_id)
    return jsonify(row_to_dict(updated))

@budget_item_bp.route('/<int:budget_item_id>', methods=['DELETE'])
def delete_budget_item(budget_item_id):
    svc_budget_item().delete(budget_item_id)
    return jsonify({'deleted': True})

cache_bp = Blueprint('cache', __name__, url_prefix='/api/cache')

def svc_cache():
    return CacheService(g.db)

@cache_bp.route('/', methods=['GET'])
def list_cache():
    rows = svc_cache().all()
    return jsonify([row_to_dict(r) for r in rows])

@cache_bp.route('/<key>', methods=['GET'])
def get_cache(key):
    row = svc_cache().get(key)
    if not row:
        return jsonify({'error': 'not found'}), 404
    return jsonify(row_to_dict(row))

@cache_bp.route('/', methods=['POST'])
def create_cache():
    data = request.get_json() or {}
    new_id = svc_cache().create(data.get('value'), data.get('expires'))
    created = svc_cache().get(new_id)
    return jsonify(row_to_dict(created)), 201

@cache_bp.route('/<key>', methods=['PUT', 'PATCH'])
def update_cache(key):
    data = request.get_json() or {}
    svc_cache().update(key, data.get('value'), data.get('expires'))
    updated = svc_cache().get(key)
    return jsonify(row_to_dict(updated))

@cache_bp.route('/<key>', methods=['DELETE'])
def delete_cache(key):
    svc_cache().delete(key)
    return jsonify({'deleted': True})

calendar_bp = Blueprint('calendar', __name__, url_prefix='/api/calendar')

def svc_calendar():
    return CalendarService(g.db)

@calendar_bp.route('/', methods=['GET'])
def list_calendar():
    rows = svc_calendar().all()
    return jsonify([row_to_dict(r) for r in rows])

@calendar_bp.route('/<int:calendar_id>', methods=['GET'])
def get_calendar(calendar_id):
    row = svc_calendar().get(calendar_id)
    if not row:
        return jsonify({'error': 'not found'}), 404
    return jsonify(row_to_dict(row))

@calendar_bp.route('/', methods=['POST'])
def create_calendar():
    data = request.get_json() or {}
    new_id = svc_calendar().create(data.get('create_date'), data.get('update_date'), data.get('calendar_date'), data.get('type_id'), data.get('updated_by'), data.get('created_by'))
    created = svc_calendar().get(new_id)
    return jsonify(row_to_dict(created)), 201

@calendar_bp.route('/<int:calendar_id>', methods=['PUT', 'PATCH'])
def update_calendar(calendar_id):
    data = request.get_json() or {}
    svc_calendar().update(calendar_id, data.get('create_date'), data.get('update_date'), data.get('calendar_date'), data.get('type_id'), data.get('updated_by'), data.get('created_by'))
    updated = svc_calendar().get(calendar_id)
    return jsonify(row_to_dict(updated))

@calendar_bp.route('/<int:calendar_id>', methods=['DELETE'])
def delete_calendar(calendar_id):
    svc_calendar().delete(calendar_id)
    return jsonify({'deleted': True})

calendar_types_bp = Blueprint('calendar_types', __name__, url_prefix='/api/calendar_types')

def svc_calendar_types():
    return CalendarTypesService(g.db)

@calendar_types_bp.route('/', methods=['GET'])
def list_calendar_types():
    rows = svc_calendar_types().all()
    return jsonify([row_to_dict(r) for r in rows])

@calendar_types_bp.route('/<int:type_id>', methods=['GET'])
def get_calendar_types(type_id):
    row = svc_calendar_types().get(type_id)
    if not row:
        return jsonify({'error': 'not found'}), 404
    return jsonify(row_to_dict(row))

@calendar_types_bp.route('/', methods=['POST'])
def create_calendar_types():
    data = request.get_json() or {}
    new_id = svc_calendar_types().create(data.get('type_name'), data.get('type_description'))
    created = svc_calendar_types().get(new_id)
    return jsonify(row_to_dict(created)), 201

@calendar_types_bp.route('/<int:type_id>', methods=['PUT', 'PATCH'])
def update_calendar_types(type_id):
    data = request.get_json() or {}
    svc_calendar_types().update(type_id, data.get('type_name'), data.get('type_description'))
    updated = svc_calendar_types().get(type_id)
    return jsonify(row_to_dict(updated))

@calendar_types_bp.route('/<int:type_id>', methods=['DELETE'])
def delete_calendar_types(type_id):
    svc_calendar_types().delete(type_id)
    return jsonify({'deleted': True})

color_bp = Blueprint('color', __name__, url_prefix='/api/color')

def svc_color():
    return ColorService(g.db)

@color_bp.route('/', methods=['GET'])
def list_color():
    rows = svc_color().all()
    return jsonify([row_to_dict(r) for r in rows])

@color_bp.route('/<int:color_id>', methods=['GET'])
def get_color(color_id):
    row = svc_color().get(color_id)
    if not row:
        return jsonify({'error': 'not found'}), 404
    return jsonify(row_to_dict(row))

@color_bp.route('/', methods=['POST'])
def create_color():
    data = request.get_json() or {}
    new_id = svc_color().create(data.get('name'), data.get('hex_value'), data.get('category'))
    created = svc_color().get(new_id)
    return jsonify(row_to_dict(created)), 201

@color_bp.route('/<int:color_id>', methods=['PUT', 'PATCH'])
def update_color(color_id):
    data = request.get_json() or {}
    svc_color().update(color_id, data.get('name'), data.get('hex_value'), data.get('category'))
    updated = svc_color().get(color_id)
    return jsonify(row_to_dict(updated))

@color_bp.route('/<int:color_id>', methods=['DELETE'])
def delete_color(color_id):
    svc_color().delete(color_id)
    return jsonify({'deleted': True})

cost_estimate_bp = Blueprint('cost_estimate', __name__, url_prefix='/api/cost_estimate')

def svc_cost_estimate():
    return CostEstimateService(g.db)

@cost_estimate_bp.route('/', methods=['GET'])
def list_cost_estimate():
    rows = svc_cost_estimate().all()
    return jsonify([row_to_dict(r) for r in rows])

@cost_estimate_bp.route('/<int:cost_estimate_id>', methods=['GET'])
def get_cost_estimate(cost_estimate_id):
    row = svc_cost_estimate().get(cost_estimate_id)
    if not row:
        return jsonify({'error': 'not found'}), 404
    return jsonify(row_to_dict(row))

@cost_estimate_bp.route('/', methods=['POST'])
def create_cost_estimate():
    data = request.get_json() or {}
    new_id = svc_cost_estimate().create(data.get('total_amount'), data.get('currency'), data.get('net_amount'), data.get('operating_cost'), data.get('admin_cost'), data.get('business_expenses'), data.get('overhead_percent'), data.get('overhead_amount'), data.get('markup_percent'), data.get('markup_amount'), data.get('notes'), data.get('created_at'), data.get('updated_at'), data.get('created_by'), data.get('updated_by'))
    created = svc_cost_estimate().get(new_id)
    return jsonify(row_to_dict(created)), 201

@cost_estimate_bp.route('/<int:cost_estimate_id>', methods=['PUT', 'PATCH'])
def update_cost_estimate(cost_estimate_id):
    data = request.get_json() or {}
    svc_cost_estimate().update(cost_estimate_id, data.get('total_amount'), data.get('currency'), data.get('net_amount'), data.get('operating_cost'), data.get('admin_cost'), data.get('business_expenses'), data.get('overhead_percent'), data.get('overhead_amount'), data.get('markup_percent'), data.get('markup_amount'), data.get('notes'), data.get('created_at'), data.get('updated_at'), data.get('created_by'), data.get('updated_by'))
    updated = svc_cost_estimate().get(cost_estimate_id)
    return jsonify(row_to_dict(updated))

@cost_estimate_bp.route('/<int:cost_estimate_id>', methods=['DELETE'])
def delete_cost_estimate(cost_estimate_id):
    svc_cost_estimate().delete(cost_estimate_id)
    return jsonify({'deleted': True})

cost_estimate_item_bp = Blueprint('cost_estimate_item', __name__, url_prefix='/api/cost_estimate_item')

def svc_cost_estimate_item():
    return CostEstimateItemService(g.db)

@cost_estimate_item_bp.route('/', methods=['GET'])
def list_cost_estimate_item():
    rows = svc_cost_estimate_item().all()
    return jsonify([row_to_dict(r) for r in rows])

@cost_estimate_item_bp.route('/<int:cost_estimate_item_id>', methods=['GET'])
def get_cost_estimate_item(cost_estimate_item_id):
    row = svc_cost_estimate_item().get(cost_estimate_item_id)
    if not row:
        return jsonify({'error': 'not found'}), 404
    return jsonify(row_to_dict(row))

@cost_estimate_item_bp.route('/', methods=['POST'])
def create_cost_estimate_item():
    data = request.get_json() or {}
    new_id = svc_cost_estimate_item().create(data.get('cost_estimate_id'), data.get('item_name'), data.get('item_description'), data.get('item_category'), data.get('unit'), data.get('quantity'), data.get('unit_cost'), data.get('line_total'))
    created = svc_cost_estimate_item().get(new_id)
    return jsonify(row_to_dict(created)), 201

@cost_estimate_item_bp.route('/<int:cost_estimate_item_id>', methods=['PUT', 'PATCH'])
def update_cost_estimate_item(cost_estimate_item_id):
    data = request.get_json() or {}
    svc_cost_estimate_item().update(cost_estimate_item_id, data.get('cost_estimate_id'), data.get('item_name'), data.get('item_description'), data.get('item_category'), data.get('unit'), data.get('quantity'), data.get('unit_cost'), data.get('line_total'))
    updated = svc_cost_estimate_item().get(cost_estimate_item_id)
    return jsonify(row_to_dict(updated))

@cost_estimate_item_bp.route('/<int:cost_estimate_item_id>', methods=['DELETE'])
def delete_cost_estimate_item(cost_estimate_item_id):
    svc_cost_estimate_item().delete(cost_estimate_item_id)
    return jsonify({'deleted': True})

customer_businesses_bp = Blueprint('customer_businesses', __name__, url_prefix='/api/customer_businesses')

def svc_customer_businesses():
    return CustomerBusinessesService(g.db)

@customer_businesses_bp.route('/', methods=['GET'])
def list_customer_businesses():
    rows = svc_customer_businesses().all()
    return jsonify([row_to_dict(r) for r in rows])

@customer_businesses_bp.route('/<int:business_id>', methods=['GET'])
def get_customer_businesses(business_id):
    row = svc_customer_businesses().get(business_id)
    if not row:
        return jsonify({'error': 'not found'}), 404
    return jsonify(row_to_dict(row))

@customer_businesses_bp.route('/', methods=['POST'])
def create_customer_businesses():
    data = request.get_json() or {}
    new_id = svc_customer_businesses().create(data.get('business_name'), data.get('business_status'), data.get('area_id'), data.get('site_id'), data.get('create_date'))
    created = svc_customer_businesses().get(new_id)
    return jsonify(row_to_dict(created)), 201

@customer_businesses_bp.route('/<int:business_id>', methods=['PUT', 'PATCH'])
def update_customer_businesses(business_id):
    data = request.get_json() or {}
    svc_customer_businesses().update(business_id, data.get('business_name'), data.get('business_status'), data.get('area_id'), data.get('site_id'), data.get('create_date'))
    updated = svc_customer_businesses().get(business_id)
    return jsonify(row_to_dict(updated))

@customer_businesses_bp.route('/<int:business_id>', methods=['DELETE'])
def delete_customer_businesses(business_id):
    svc_customer_businesses().delete(business_id)
    return jsonify({'deleted': True})

customer_types_bp = Blueprint('customer_types', __name__, url_prefix='/api/customer_types')

def svc_customer_types():
    return CustomerTypesService(g.db)

@customer_types_bp.route('/', methods=['GET'])
def list_customer_types():
    rows = svc_customer_types().all()
    return jsonify([row_to_dict(r) for r in rows])

@customer_types_bp.route('/<int:type_id>', methods=['GET'])
def get_customer_types(type_id):
    row = svc_customer_types().get(type_id)
    if not row:
        return jsonify({'error': 'not found'}), 404
    return jsonify(row_to_dict(row))

@customer_types_bp.route('/', methods=['POST'])
def create_customer_types():
    data = request.get_json() or {}
    new_id = svc_customer_types().create(data.get('type_name'))
    created = svc_customer_types().get(new_id)
    return jsonify(row_to_dict(created)), 201

@customer_types_bp.route('/<int:type_id>', methods=['PUT', 'PATCH'])
def update_customer_types(type_id):
    data = request.get_json() or {}
    svc_customer_types().update(type_id, data.get('type_name'))
    updated = svc_customer_types().get(type_id)
    return jsonify(row_to_dict(updated))

@customer_types_bp.route('/<int:type_id>', methods=['DELETE'])
def delete_customer_types(type_id):
    svc_customer_types().delete(type_id)
    return jsonify({'deleted': True})

customers_bp = Blueprint('customers', __name__, url_prefix='/api/customers')

def svc_customers():
    return CustomersService(g.db)

@customers_bp.route('/', methods=['GET'])
def list_customers():
    rows = svc_customers().all()
    return jsonify([row_to_dict(r) for r in rows])

@customers_bp.route('/<int:customer_id>', methods=['GET'])
def get_customers(customer_id):
    row = svc_customers().get(customer_id)
    if not row:
        return jsonify({'error': 'not found'}), 404
    return jsonify(row_to_dict(row))

@customers_bp.route('/', methods=['POST'])
def create_customers():
    data = request.get_json() or {}
    new_id = svc_customers().create(data.get('fullname'), data.get('email_address'), data.get('phone_number'), data.get('status'), data.get('main_contact_id'), data.get('business_id'), data.get('customer_type_id'), data.get('create_date'))
    created = svc_customers().get(new_id)
    return jsonify(row_to_dict(created)), 201

@customers_bp.route('/<int:customer_id>', methods=['PUT', 'PATCH'])
def update_customers(customer_id):
    data = request.get_json() or {}
    svc_customers().update(customer_id, data.get('fullname'), data.get('email_address'), data.get('phone_number'), data.get('status'), data.get('main_contact_id'), data.get('business_id'), data.get('customer_type_id'), data.get('create_date'))
    updated = svc_customers().get(customer_id)
    return jsonify(row_to_dict(updated))

@customers_bp.route('/<int:customer_id>', methods=['DELETE'])
def delete_customers(customer_id):
    svc_customers().delete(customer_id)
    return jsonify({'deleted': True})

issue_item_bp = Blueprint('issue_item', __name__, url_prefix='/api/issue_item')

def svc_issue_item():
    return IssueItemService(g.db)

@issue_item_bp.route('/', methods=['GET'])
def list_issue_item():
    rows = svc_issue_item().all()
    return jsonify([row_to_dict(r) for r in rows])

@issue_item_bp.route('/<int:issue_item_id>', methods=['GET'])
def get_issue_item(issue_item_id):
    row = svc_issue_item().get(issue_item_id)
    if not row:
        return jsonify({'error': 'not found'}), 404
    return jsonify(row_to_dict(row))

@issue_item_bp.route('/', methods=['POST'])
def create_issue_item():
    data = request.get_json() or {}
    new_id = svc_issue_item().create(data.get('issue_id'), data.get('item_title'), data.get('item_description'), data.get('category'), data.get('item_status'), data.get('assigned_to'), data.get('assigned_date'), data.get('completed_date'), data.get('priority'), data.get('estimated_hours'), data.get('actual_hours'), data.get('created_at'), data.get('updated_at'), data.get('created_by'), data.get('updated_by'))
    created = svc_issue_item().get(new_id)
    return jsonify(row_to_dict(created)), 201

@issue_item_bp.route('/<int:issue_item_id>', methods=['PUT', 'PATCH'])
def update_issue_item(issue_item_id):
    data = request.get_json() or {}
    svc_issue_item().update(issue_item_id, data.get('issue_id'), data.get('item_title'), data.get('item_description'), data.get('category'), data.get('item_status'), data.get('assigned_to'), data.get('assigned_date'), data.get('completed_date'), data.get('priority'), data.get('estimated_hours'), data.get('actual_hours'), data.get('created_at'), data.get('updated_at'), data.get('created_by'), data.get('updated_by'))
    updated = svc_issue_item().get(issue_item_id)
    return jsonify(row_to_dict(updated))

@issue_item_bp.route('/<int:issue_item_id>', methods=['DELETE'])
def delete_issue_item(issue_item_id):
    svc_issue_item().delete(issue_item_id)
    return jsonify({'deleted': True})

issues_bp = Blueprint('issues', __name__, url_prefix='/api/issues')

def svc_issues():
    return IssuesService(g.db)

@issues_bp.route('/', methods=['GET'])
def list_issues():
    rows = svc_issues().all()
    return jsonify([row_to_dict(r) for r in rows])

@issues_bp.route('/<int:issue_id>', methods=['GET'])
def get_issues(issue_id):
    row = svc_issues().get(issue_id)
    if not row:
        return jsonify({'error': 'not found'}), 404
    return jsonify(row_to_dict(row))

@issues_bp.route('/', methods=['POST'])
def create_issues():
    data = request.get_json() or {}
    new_id = svc_issues().create(data.get('issue_title'), data.get('issue_description'), data.get('issue_date'), data.get('issue_owner'), data.get('issue_status'), data.get('issue_calendar'))
    created = svc_issues().get(new_id)
    return jsonify(row_to_dict(created)), 201

@issues_bp.route('/<int:issue_id>', methods=['PUT', 'PATCH'])
def update_issues(issue_id):
    data = request.get_json() or {}
    svc_issues().update(issue_id, data.get('issue_title'), data.get('issue_description'), data.get('issue_date'), data.get('issue_owner'), data.get('issue_status'), data.get('issue_calendar'))
    updated = svc_issues().get(issue_id)
    return jsonify(row_to_dict(updated))

@issues_bp.route('/<int:issue_id>', methods=['DELETE'])
def delete_issues(issue_id):
    svc_issues().delete(issue_id)
    return jsonify({'deleted': True})

permission_bp = Blueprint('permission', __name__, url_prefix='/api/permission')

def svc_permission():
    return PermissionService(g.db)

@permission_bp.route('/', methods=['GET'])
def list_permission():
    rows = svc_permission().all()
    return jsonify([row_to_dict(r) for r in rows])

@permission_bp.route('/<int:permission_id>', methods=['GET'])
def get_permission(permission_id):
    row = svc_permission().get(permission_id)
    if not row:
        return jsonify({'error': 'not found'}), 404
    return jsonify(row_to_dict(row))

@permission_bp.route('/', methods=['POST'])
def create_permission():
    data = request.get_json() or {}
    new_id = svc_permission().create(data.get('permission_name'), data.get('permission_description'), data.get('group_id'))
    created = svc_permission().get(new_id)
    return jsonify(row_to_dict(created)), 201

@permission_bp.route('/<int:permission_id>', methods=['PUT', 'PATCH'])
def update_permission(permission_id):
    data = request.get_json() or {}
    svc_permission().update(permission_id, data.get('permission_name'), data.get('permission_description'), data.get('group_id'))
    updated = svc_permission().get(permission_id)
    return jsonify(row_to_dict(updated))

@permission_bp.route('/<int:permission_id>', methods=['DELETE'])
def delete_permission(permission_id):
    svc_permission().delete(permission_id)
    return jsonify({'deleted': True})

permission_group_bp = Blueprint('permission_group', __name__, url_prefix='/api/permission_group')

def svc_permission_group():
    return PermissionGroupService(g.db)

@permission_group_bp.route('/', methods=['GET'])
def list_permission_group():
    rows = svc_permission_group().all()
    return jsonify([row_to_dict(r) for r in rows])

@permission_group_bp.route('/<int:group_id>', methods=['GET'])
def get_permission_group(group_id):
    row = svc_permission_group().get(group_id)
    if not row:
        return jsonify({'error': 'not found'}), 404
    return jsonify(row_to_dict(row))

@permission_group_bp.route('/', methods=['POST'])
def create_permission_group():
    data = request.get_json() or {}
    new_id = svc_permission_group().create(data.get('group_name'), data.get('group_description'))
    created = svc_permission_group().get(new_id)
    return jsonify(row_to_dict(created)), 201

@permission_group_bp.route('/<int:group_id>', methods=['PUT', 'PATCH'])
def update_permission_group(group_id):
    data = request.get_json() or {}
    svc_permission_group().update(group_id, data.get('group_name'), data.get('group_description'))
    updated = svc_permission_group().get(group_id)
    return jsonify(row_to_dict(updated))

@permission_group_bp.route('/<int:group_id>', methods=['DELETE'])
def delete_permission_group(group_id):
    svc_permission_group().delete(group_id)
    return jsonify({'deleted': True})

priority_list_bp = Blueprint('priority_list', __name__, url_prefix='/api/priority_list')

def svc_priority_list():
    return PriorityListService(g.db)

@priority_list_bp.route('/', methods=['GET'])
def list_priority_list():
    rows = svc_priority_list().all()
    return jsonify([row_to_dict(r) for r in rows])

@priority_list_bp.route('/<int:priority_id>', methods=['GET'])
def get_priority_list(priority_id):
    row = svc_priority_list().get(priority_id)
    if not row:
        return jsonify({'error': 'not found'}), 404
    return jsonify(row_to_dict(row))

@priority_list_bp.route('/', methods=['POST'])
def create_priority_list():
    data = request.get_json() or {}
    new_id = svc_priority_list().create(data.get('priority_name'))
    created = svc_priority_list().get(new_id)
    return jsonify(row_to_dict(created)), 201

@priority_list_bp.route('/<int:priority_id>', methods=['PUT', 'PATCH'])
def update_priority_list(priority_id):
    data = request.get_json() or {}
    svc_priority_list().update(priority_id, data.get('priority_name'))
    updated = svc_priority_list().get(priority_id)
    return jsonify(row_to_dict(updated))

@priority_list_bp.route('/<int:priority_id>', methods=['DELETE'])
def delete_priority_list(priority_id):
    svc_priority_list().delete(priority_id)
    return jsonify({'deleted': True})

project_api_bp = Blueprint('project_api', __name__, url_prefix='/api/project')

def svc_project():
    return ProjectService(g.db)

@project_api_bp.route('/', methods=['GET'])
def list_project():
    rows = svc_project().all()
    return jsonify([row_to_dict(r) for r in rows])

@project_api_bp.route('/<int:project_id>', methods=['GET'])
def get_project(project_id):
    row = svc_project().get(project_id)
    if not row:
        return jsonify({'error': 'not found'}), 404
    return jsonify(row_to_dict(row))

@project_api_bp.route('/', methods=['POST'])
def create_project():
    data = request.get_json() or {}
    new_id = svc_project().create(data.get('project'), data.get('description'), data.get('create_date'), data.get('update_date'), data.get('updated_by'), data.get('calendar_id'), data.get('color_id'), data.get('user_id'), data.get('archive_id'), data.get('team_id'), data.get('current_status_id'), data.get('issue_id'), data.get('user_role_id'), data.get('type_id'), data.get('location_id'), data.get('schematics_id'), data.get('cost_estimate_id'), data.get('budget_id'), data.get('diviation_exist'), data.get('priority_id'))
    created = svc_project().get(new_id)
    return jsonify(row_to_dict(created)), 201

@project_api_bp.route('/<int:project_id>', methods=['PUT', 'PATCH'])
def update_project(project_id):
    data = request.get_json() or {}
    svc_project().update(project_id, data.get('project'), data.get('description'), data.get('create_date'), data.get('update_date'), data.get('updated_by'), data.get('calendar_id'), data.get('color_id'), data.get('user_id'), data.get('archive_id'), data.get('team_id'), data.get('current_status_id'), data.get('issue_id'), data.get('user_role_id'), data.get('type_id'), data.get('location_id'), data.get('schematics_id'), data.get('cost_estimate_id'), data.get('budget_id'), data.get('diviation_exist'), data.get('priority_id'))
    updated = svc_project().get(project_id)
    return jsonify(row_to_dict(updated))

@project_api_bp.route('/<int:project_id>', methods=['DELETE'])
def delete_project(project_id):
    svc_project().delete(project_id)
    return jsonify({'deleted': True})

project_archive_bp = Blueprint('project_archive', __name__, url_prefix='/api/project_archive')

def svc_project_archive():
    return ProjectArchiveService(g.db)

@project_archive_bp.route('/', methods=['GET'])
def list_project_archive():
    rows = svc_project_archive().all()
    return jsonify([row_to_dict(r) for r in rows])

@project_archive_bp.route('/<int:archive_id>', methods=['GET'])
def get_project_archive(archive_id):
    row = svc_project_archive().get(archive_id)
    if not row:
        return jsonify({'error': 'not found'}), 404
    return jsonify(row_to_dict(row))

@project_archive_bp.route('/', methods=['POST'])
def create_project_archive():
    data = request.get_json() or {}
    new_id = svc_project_archive().create(data.get('archived'), data.get('archive_date'))
    created = svc_project_archive().get(new_id)
    return jsonify(row_to_dict(created)), 201

@project_archive_bp.route('/<int:archive_id>', methods=['PUT', 'PATCH'])
def update_project_archive(archive_id):
    data = request.get_json() or {}
    svc_project_archive().update(archive_id, data.get('archived'), data.get('archive_date'))
    updated = svc_project_archive().get(archive_id)
    return jsonify(row_to_dict(updated))

@project_archive_bp.route('/<int:archive_id>', methods=['DELETE'])
def delete_project_archive(archive_id):
    svc_project_archive().delete(archive_id)
    return jsonify({'deleted': True})

project_status_bp = Blueprint('project_status', __name__, url_prefix='/api/project_status')

def svc_project_status():
    return ProjectStatusService(g.db)

@project_status_bp.route('/', methods=['GET'])
def list_project_status():
    rows = svc_project_status().all()
    return jsonify([row_to_dict(r) for r in rows])

@project_status_bp.route('/<int:status_id>', methods=['GET'])
def get_project_status(status_id):
    row = svc_project_status().get(status_id)
    if not row:
        return jsonify({'error': 'not found'}), 404
    return jsonify(row_to_dict(row))

@project_status_bp.route('/', methods=['POST'])
def create_project_status():
    data = request.get_json() or {}
    new_id = svc_project_status().create(data.get('status_name'), data.get('status_priority'))
    created = svc_project_status().get(new_id)
    return jsonify(row_to_dict(created)), 201

@project_status_bp.route('/<int:status_id>', methods=['PUT', 'PATCH'])
def update_project_status(status_id):
    data = request.get_json() or {}
    svc_project_status().update(status_id, data.get('status_name'), data.get('status_priority'))
    updated = svc_project_status().get(status_id)
    return jsonify(row_to_dict(updated))

@project_status_bp.route('/<int:status_id>', methods=['DELETE'])
def delete_project_status(status_id):
    svc_project_status().delete(status_id)
    return jsonify({'deleted': True})

project_type_bp = Blueprint('project_type', __name__, url_prefix='/api/project_type')

def svc_project_type():
    return ProjectTypeService(g.db)

@project_type_bp.route('/', methods=['GET'])
def list_project_type():
    rows = svc_project_type().all()
    return jsonify([row_to_dict(r) for r in rows])

@project_type_bp.route('/<int:type_id>', methods=['GET'])
def get_project_type(type_id):
    row = svc_project_type().get(type_id)
    if not row:
        return jsonify({'error': 'not found'}), 404
    return jsonify(row_to_dict(row))

@project_type_bp.route('/', methods=['POST'])
def create_project_type():
    data = request.get_json() or {}
    new_id = svc_project_type().create(data.get('type_name'), data.get('type_description'))
    created = svc_project_type().get(new_id)
    return jsonify(row_to_dict(created)), 201

@project_type_bp.route('/<int:type_id>', methods=['PUT', 'PATCH'])
def update_project_type(type_id):
    data = request.get_json() or {}
    svc_project_type().update(type_id, data.get('type_name'), data.get('type_description'))
    updated = svc_project_type().get(type_id)
    return jsonify(row_to_dict(updated))

@project_type_bp.route('/<int:type_id>', methods=['DELETE'])
def delete_project_type(type_id):
    svc_project_type().delete(type_id)
    return jsonify({'deleted': True})

role_bp = Blueprint('role', __name__, url_prefix='/api/role')

def svc_role():
    return RoleService(g.db)

@role_bp.route('/', methods=['GET'])
def list_role():
    rows = svc_role().all()
    return jsonify([row_to_dict(r) for r in rows])

@role_bp.route('/<int:role_id>', methods=['GET'])
def get_role(role_id):
    row = svc_role().get(role_id)
    if not row:
        return jsonify({'error': 'not found'}), 404
    return jsonify(row_to_dict(row))

@role_bp.route('/', methods=['POST'])
def create_role():
    data = request.get_json() or {}
    new_id = svc_role().create(data.get('role_name'), data.get('role_description'))
    created = svc_role().get(new_id)
    return jsonify(row_to_dict(created)), 201

@role_bp.route('/<int:role_id>', methods=['PUT', 'PATCH'])
def update_role(role_id):
    data = request.get_json() or {}
    svc_role().update(role_id, data.get('role_name'), data.get('role_description'))
    updated = svc_role().get(role_id)
    return jsonify(row_to_dict(updated))

@role_bp.route('/<int:role_id>', methods=['DELETE'])
def delete_role(role_id):
    svc_role().delete(role_id)
    return jsonify({'deleted': True})

role_permission_map_bp = Blueprint('role_permission_map', __name__, url_prefix='/api/role_permission_map')

def svc_role_permission_map():
    return RolePermissionMapService(g.db)

@role_permission_map_bp.route('/', methods=['GET'])
def list_role_permission_map():
    rows = svc_role_permission_map().all()
    return jsonify([row_to_dict(r) for r in rows])

@role_permission_map_bp.route('/<int:rpm_id>', methods=['GET'])
def get_role_permission_map(rpm_id):
    row = svc_role_permission_map().get(rpm_id)
    if not row:
        return jsonify({'error': 'not found'}), 404
    return jsonify(row_to_dict(row))

@role_permission_map_bp.route('/', methods=['POST'])
def create_role_permission_map():
    data = request.get_json() or {}
    new_id = svc_role_permission_map().create(data.get('role_id'), data.get('permission_id'))
    created = svc_role_permission_map().get(new_id)
    return jsonify(row_to_dict(created)), 201

@role_permission_map_bp.route('/<int:rpm_id>', methods=['PUT', 'PATCH'])
def update_role_permission_map(rpm_id):
    data = request.get_json() or {}
    svc_role_permission_map().update(rpm_id, data.get('role_id'), data.get('permission_id'))
    updated = svc_role_permission_map().get(rpm_id)
    return jsonify(row_to_dict(updated))

@role_permission_map_bp.route('/<int:rpm_id>', methods=['DELETE'])
def delete_role_permission_map(rpm_id):
    svc_role_permission_map().delete(rpm_id)
    return jsonify({'deleted': True})

role_permissions_bp = Blueprint('role_permissions', __name__, url_prefix='/api/role_permissions')

def svc_role_permissions():
    return RolePermissionsService(g.db)

@role_permissions_bp.route('/', methods=['GET'])
def list_role_permissions():
    rows = svc_role_permissions().all()
    return jsonify([row_to_dict(r) for r in rows])

@role_permissions_bp.route('/<int:permission_id>', methods=['GET'])
def get_role_permissions(permission_id):
    row = svc_role_permissions().get(permission_id)
    if not row:
        return jsonify({'error': 'not found'}), 404
    return jsonify(row_to_dict(row))

@role_permissions_bp.route('/', methods=['POST'])
def create_role_permissions():
    data = request.get_json() or {}
    new_id = svc_role_permissions().create(data.get('permission_name'), data.get('permission_level'), data.get('permission_description'))
    created = svc_role_permissions().get(new_id)
    return jsonify(row_to_dict(created)), 201

@role_permissions_bp.route('/<int:permission_id>', methods=['PUT', 'PATCH'])
def update_role_permissions(permission_id):
    data = request.get_json() or {}
    svc_role_permissions().update(permission_id, data.get('permission_name'), data.get('permission_level'), data.get('permission_description'))
    updated = svc_role_permissions().get(permission_id)
    return jsonify(row_to_dict(updated))

@role_permissions_bp.route('/<int:permission_id>', methods=['DELETE'])
def delete_role_permissions(permission_id):
    svc_role_permissions().delete(permission_id)
    return jsonify({'deleted': True})

schematics_bp = Blueprint('schematics', __name__, url_prefix='/api/schematics')

def svc_schematics():
    return SchematicsService(g.db)

@schematics_bp.route('/', methods=['GET'])
def list_schematics():
    rows = svc_schematics().all()
    return jsonify([row_to_dict(r) for r in rows])

@schematics_bp.route('/<int:schematics_id>', methods=['GET'])
def get_schematics(schematics_id):
    row = svc_schematics().get(schematics_id)
    if not row:
        return jsonify({'error': 'not found'}), 404
    return jsonify(row_to_dict(row))

@schematics_bp.route('/', methods=['POST'])
def create_schematics():
    data = request.get_json() or {}
    new_id = svc_schematics().create(data.get('schematics_path'), data.get('schematics_notes'), data.get('schematics_create_date'), data.get('schematics_update_date'), data.get('schematics_uploaded_by'), data.get('schematics_modified_by'), data.get('schematics_owner'), data.get('schematics_customer'), data.get('schematics_validated'), data.get('schematics_validated_by'), data.get('schematics_validated_date'))
    created = svc_schematics().get(new_id)
    return jsonify(row_to_dict(created)), 201

@schematics_bp.route('/<int:schematics_id>', methods=['PUT', 'PATCH'])
def update_schematics(schematics_id):
    data = request.get_json() or {}
    svc_schematics().update(schematics_id, data.get('schematics_path'), data.get('schematics_notes'), data.get('schematics_create_date'), data.get('schematics_update_date'), data.get('schematics_uploaded_by'), data.get('schematics_modified_by'), data.get('schematics_owner'), data.get('schematics_customer'), data.get('schematics_validated'), data.get('schematics_validated_by'), data.get('schematics_validated_date'))
    updated = svc_schematics().get(schematics_id)
    return jsonify(row_to_dict(updated))

@schematics_bp.route('/<int:schematics_id>', methods=['DELETE'])
def delete_schematics(schematics_id):
    svc_schematics().delete(schematics_id)
    return jsonify({'deleted': True})

site_bp = Blueprint('site', __name__, url_prefix='/api/site')

def svc_site():
    return SiteService(g.db)

@site_bp.route('/', methods=['GET'])
def list_site():
    rows = svc_site().all()
    return jsonify([row_to_dict(r) for r in rows])

@site_bp.route('/<int:site_id>', methods=['GET'])
def get_site(site_id):
    row = svc_site().get(site_id)
    if not row:
        return jsonify({'error': 'not found'}), 404
    return jsonify(row_to_dict(row))

@site_bp.route('/', methods=['POST'])
def create_site():
    data = request.get_json() or {}
    new_id = svc_site().create(data.get('site_type'), data.get('scale'), data.get('special_alerts'), data.get('entrepreneur'), data.get('site_manager'), data.get('site_office'), data.get('entrance_key_required'), data.get('cevilians_on_sie'), data.get('personel_on_site'), data.get('courses_required'), data.get('ID06_required'), data.get('enlistment_on_site'), data.get('special_equipment_required'), data.get('free_field_1'), data.get('free_field_2'), data.get('free_field_3'), data.get('free_field_4'), data.get('free_field_5'), data.get('create_date'), data.get('updated_at'), data.get('created_by'), data.get('updated_by'))
    created = svc_site().get(new_id)
    return jsonify(row_to_dict(created)), 201

@site_bp.route('/<int:site_id>', methods=['PUT', 'PATCH'])
def update_site(site_id):
    data = request.get_json() or {}
    svc_site().update(site_id, data.get('site_type'), data.get('scale'), data.get('special_alerts'), data.get('entrepreneur'), data.get('site_manager'), data.get('site_office'), data.get('entrance_key_required'), data.get('cevilians_on_sie'), data.get('personel_on_site'), data.get('courses_required'), data.get('ID06_required'), data.get('enlistment_on_site'), data.get('special_equipment_required'), data.get('free_field_1'), data.get('free_field_2'), data.get('free_field_3'), data.get('free_field_4'), data.get('free_field_5'), data.get('create_date'), data.get('updated_at'), data.get('created_by'), data.get('updated_by'))
    updated = svc_site().get(site_id)
    return jsonify(row_to_dict(updated))

@site_bp.route('/<int:site_id>', methods=['DELETE'])
def delete_site(site_id):
    svc_site().delete(site_id)
    return jsonify({'deleted': True})

site_types_bp = Blueprint('site_types', __name__, url_prefix='/api/site_types')

def svc_site_types():
    return SiteTypesService(g.db)

@site_types_bp.route('/', methods=['GET'])
def list_site_types():
    rows = svc_site_types().all()
    return jsonify([row_to_dict(r) for r in rows])

@site_types_bp.route('/<int:type_id>', methods=['GET'])
def get_site_types(type_id):
    row = svc_site_types().get(type_id)
    if not row:
        return jsonify({'error': 'not found'}), 404
    return jsonify(row_to_dict(row))

@site_types_bp.route('/', methods=['POST'])
def create_site_types():
    data = request.get_json() or {}
    new_id = svc_site_types().create(data.get('type_name'))
    created = svc_site_types().get(new_id)
    return jsonify(row_to_dict(created)), 201

@site_types_bp.route('/<int:type_id>', methods=['PUT', 'PATCH'])
def update_site_types(type_id):
    data = request.get_json() or {}
    svc_site_types().update(type_id, data.get('type_name'))
    updated = svc_site_types().get(type_id)
    return jsonify(row_to_dict(updated))

@site_types_bp.route('/<int:type_id>', methods=['DELETE'])
def delete_site_types(type_id):
    svc_site_types().delete(type_id)
    return jsonify({'deleted': True})

team_api_bp = Blueprint('team_api', __name__, url_prefix='/api/team')

def svc_team():
    return TeamService(g.db)

@team_api_bp.route('/', methods=['GET'])
def list_team():
    rows = svc_team().all()
    return jsonify([row_to_dict(r) for r in rows])

@team_api_bp.route('/<int:team_id>', methods=['GET'])
def get_team(team_id):
    row = svc_team().get(team_id)
    if not row:
        return jsonify({'error': 'not found'}), 404
    return jsonify(row_to_dict(row))

@team_api_bp.route('/', methods=['POST'])
def create_team():
    data = request.get_json() or {}
    new_id = svc_team().create(data.get('team_name'), data.get('created_date'), data.get('description'), data.get('area_id'))
    created = svc_team().get(new_id)
    return jsonify(row_to_dict(created)), 201

@team_api_bp.route('/<int:team_id>', methods=['PUT', 'PATCH'])
def update_team(team_id):
    data = request.get_json() or {}
    svc_team().update(team_id, data.get('team_name'), data.get('created_date'), data.get('description'), data.get('area_id'))
    updated = svc_team().get(team_id)
    return jsonify(row_to_dict(updated))

@team_api_bp.route('/<int:team_id>', methods=['DELETE'])
def delete_team(team_id):
    svc_team().delete(team_id)
    return jsonify({'deleted': True})

user_bp = Blueprint('user', __name__, url_prefix='/api/user')

def svc_user():
    return UserService(g.db)

@user_bp.route('/', methods=['GET'])
def list_user():
    rows = svc_user().all()
    return jsonify([row_to_dict(r) for r in rows])

@user_bp.route('/<int:user_id>', methods=['GET'])
def get_user(user_id):
    row = svc_user().get(user_id)
    if not row:
        return jsonify({'error': 'not found'}), 404
    return jsonify(row_to_dict(row))

@user_bp.route('/', methods=['POST'])
def create_user():
    data = request.get_json() or {}
    new_id = svc_user().create(data.get('username'), data.get('password'), data.get('email_address'), data.get('created_at'), data.get('team_id'), data.get('is_auth'), data.get('auth_date'), data.get('auth_token_id'))
    created = svc_user().get(new_id)
    return jsonify(row_to_dict(created)), 201

@user_bp.route('/<int:user_id>', methods=['PUT', 'PATCH'])
def update_user(user_id):
    data = request.get_json() or {}
    svc_user().update(user_id, data.get('username'), data.get('password'), data.get('email_address'), data.get('created_at'), data.get('team_id'), data.get('is_auth'), data.get('auth_date'), data.get('auth_token_id'))
    updated = svc_user().get(user_id)
    return jsonify(row_to_dict(updated))

@user_bp.route('/<int:user_id>', methods=['DELETE'])
def delete_user(user_id):
    svc_user().delete(user_id)
    return jsonify({'deleted': True})

user_role_map_bp = Blueprint('user_role_map', __name__, url_prefix='/api/user_role_map')

def svc_user_role_map():
    return UserRoleMapService(g.db)

@user_role_map_bp.route('/', methods=['GET'])
def list_user_role_map():
    rows = svc_user_role_map().all()
    return jsonify([row_to_dict(r) for r in rows])

@user_role_map_bp.route('/<int:urm_id>', methods=['GET'])
def get_user_role_map(urm_id):
    row = svc_user_role_map().get(urm_id)
    if not row:
        return jsonify({'error': 'not found'}), 404
    return jsonify(row_to_dict(row))

@user_role_map_bp.route('/', methods=['POST'])
def create_user_role_map():
    data = request.get_json() or {}
    new_id = svc_user_role_map().create(data.get('user_id'), data.get('role_id'))
    created = svc_user_role_map().get(new_id)
    return jsonify(row_to_dict(created)), 201

@user_role_map_bp.route('/<int:urm_id>', methods=['PUT', 'PATCH'])
def update_user_role_map(urm_id):
    data = request.get_json() or {}
    svc_user_role_map().update(urm_id, data.get('user_id'), data.get('role_id'))
    updated = svc_user_role_map().get(urm_id)
    return jsonify(row_to_dict(updated))

@user_role_map_bp.route('/<int:urm_id>', methods=['DELETE'])
def delete_user_role_map(urm_id):
    svc_user_role_map().delete(urm_id)
    return jsonify({'deleted': True})

GENERATED_BLUEPRINTS = [area_bp, area_types_bp, auth_tokens_bp, budget_bp, budget_archive_bp, budget_item_bp, cache_bp, calendar_bp, calendar_types_bp, color_bp, cost_estimate_bp, cost_estimate_item_bp, customer_businesses_bp, customer_types_bp, customers_bp, issue_item_bp, issues_bp, permission_bp, permission_group_bp, priority_list_bp, project_api_bp, project_archive_bp, project_status_bp, project_type_bp, role_bp, role_permission_map_bp, role_permissions_bp, schematics_bp, site_bp, site_types_bp, team_api_bp, user_bp, user_role_map_bp]
