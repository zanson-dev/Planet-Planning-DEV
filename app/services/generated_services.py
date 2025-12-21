from dao.generated_daos import AreaDAO, AreaTypesDAO, AuthTokensDAO, BudgetDAO, BudgetArchiveDAO, BudgetItemDAO, CacheDAO, CalendarDAO, CalendarTypesDAO, ColorDAO, CostEstimateDAO, CostEstimateItemDAO, CustomerBusinessesDAO, CustomerTypesDAO, CustomersDAO, IssueItemDAO, IssuesDAO, PermissionDAO, PermissionGroupDAO, PriorityListDAO, ProjectDAO, ProjectArchiveDAO, ProjectStatusDAO, ProjectTypeDAO, RoleDAO, RolePermissionMapDAO, RolePermissionsDAO, SchematicsDAO, SiteDAO, SiteTypesDAO, TeamDAO, UserDAO, UserRoleMapDAO

class AreaService:
    def __init__(self, db):
        self.dao = AreaDAO(db)

    def get(self, area_id):
        return self.dao.get(area_id)

    def all(self):
        return self.dao.all()

    def create(self, area_name=None, area_type_id=None, region=None, country=None, postal_code=None, latitude=None, longitude=None):
        return self.dao.create(area_name, area_type_id, region, country, postal_code, latitude, longitude)

    def update(self, area_id, area_name, area_type_id, region, country, postal_code, latitude, longitude):
        return self.dao.update(area_id, area_name, area_type_id, region, country, postal_code, latitude, longitude)

    def delete(self, area_id):
        return self.dao.delete(area_id)

class AreaTypesService:
    def __init__(self, db):
        self.dao = AreaTypesDAO(db)

    def get(self, area_type_id):
        return self.dao.get(area_type_id)

    def all(self):
        return self.dao.all()

    def create(self, area_type=None):
        return self.dao.create(area_type)

    def update(self, area_type_id, area_type):
        return self.dao.update(area_type_id, area_type)

    def delete(self, area_type_id):
        return self.dao.delete(area_type_id)

class AuthTokensService:
    def __init__(self, db):
        self.dao = AuthTokensDAO(db)

    def get(self, id):
        return self.dao.get(id)

    def all(self):
        return self.dao.all()

    def create(self, user_id=None, token=None, expires_at=None, created_at=None):
        return self.dao.create(user_id, token, expires_at, created_at)

    def update(self, id, user_id, token, expires_at, created_at):
        return self.dao.update(id, user_id, token, expires_at, created_at)

    def delete(self, id):
        return self.dao.delete(id)

class BudgetService:
    def __init__(self, db):
        self.dao = BudgetDAO(db)

    def get(self, budget_id):
        return self.dao.get(budget_id)

    def all(self):
        return self.dao.all()

    def create(self, total_amount=None, currency=None, expected_revenue=None, expected_profit=None, fixed_costs=None, variable_costs=None, notes=None, created_at=None, updated_at=None, created_by=None, updated_by=None):
        return self.dao.create(total_amount, currency, expected_revenue, expected_profit, fixed_costs, variable_costs, notes, created_at, updated_at, created_by, updated_by)

    def update(self, budget_id, total_amount, currency, expected_revenue, expected_profit, fixed_costs, variable_costs, notes, created_at, updated_at, created_by, updated_by):
        return self.dao.update(budget_id, total_amount, currency, expected_revenue, expected_profit, fixed_costs, variable_costs, notes, created_at, updated_at, created_by, updated_by)

    def delete(self, budget_id):
        return self.dao.delete(budget_id)

class BudgetArchiveService:
    def __init__(self, db):
        self.dao = BudgetArchiveDAO(db)

    def get(self, budget_archive_id):
        return self.dao.get(budget_archive_id)

    def all(self):
        return self.dao.all()

    def create(self, source_budget_id=None, name=None, description=None, version=None, total_amount=None, currency=None, expected_revenue=None, expected_profit=None, fixed_costs=None, variable_costs=None, notes=None, archived_at=None, archived_by=None):
        return self.dao.create(source_budget_id, name, description, version, total_amount, currency, expected_revenue, expected_profit, fixed_costs, variable_costs, notes, archived_at, archived_by)

    def update(self, budget_archive_id, source_budget_id, name, description, version, total_amount, currency, expected_revenue, expected_profit, fixed_costs, variable_costs, notes, archived_at, archived_by):
        return self.dao.update(budget_archive_id, source_budget_id, name, description, version, total_amount, currency, expected_revenue, expected_profit, fixed_costs, variable_costs, notes, archived_at, archived_by)

    def delete(self, budget_archive_id):
        return self.dao.delete(budget_archive_id)

class BudgetItemService:
    def __init__(self, db):
        self.dao = BudgetItemDAO(db)

    def get(self, budget_item_id):
        return self.dao.get(budget_item_id)

    def all(self):
        return self.dao.all()

    def create(self, budget_id=None, description=None, unit_cost=None, line_total=None, budget_category_id=None):
        return self.dao.create(budget_id, description, unit_cost, line_total, budget_category_id)

    def update(self, budget_item_id, budget_id, description, unit_cost, line_total, budget_category_id=None):
        return self.dao.update(budget_item_id, budget_id, description, unit_cost, line_total, budget_category_id)

    def delete(self, budget_item_id):
        return self.dao.delete(budget_item_id)

class CacheService:
    def __init__(self, db):
        self.dao = CacheDAO(db)

    def get(self, key):
        return self.dao.get(key)

    def all(self):
        return self.dao.all()

    def create(self, value=None, expires=None):
        return self.dao.create(value, expires)

    def update(self, key, value, expires):
        return self.dao.update(key, value, expires)

    def delete(self, key):
        return self.dao.delete(key)

class CalendarService:
    def __init__(self, db):
        self.dao = CalendarDAO(db)

    def get(self, calendar_id):
        return self.dao.get(calendar_id)

    def all(self):
        return self.dao.all()

    def create(self, create_date=None, update_date=None, calendar_date=None, type_id=None, updated_by=None, created_by=None):
        return self.dao.create(create_date, update_date, calendar_date, type_id, updated_by, created_by)

    def update(self, calendar_id, create_date, update_date, calendar_date, type_id, updated_by, created_by):
        return self.dao.update(calendar_id, create_date, update_date, calendar_date, type_id, updated_by, created_by)

    def delete(self, calendar_id):
        return self.dao.delete(calendar_id)

class CalendarTypesService:
    def __init__(self, db):
        self.dao = CalendarTypesDAO(db)

    def get(self, type_id):
        return self.dao.get(type_id)

    def all(self):
        return self.dao.all()

    def create(self, type_name=None, type_description=None):
        return self.dao.create(type_name, type_description)

    def update(self, type_id, type_name, type_description):
        return self.dao.update(type_id, type_name, type_description)

    def delete(self, type_id):
        return self.dao.delete(type_id)

class ColorService:
    def __init__(self, db):
        self.dao = ColorDAO(db)

    def get(self, color_id):
        return self.dao.get(color_id)

    def all(self):
        return self.dao.all()

    def create(self, name=None, hex_value=None, category=None):
        return self.dao.create(name, hex_value, category)

    def update(self, color_id, name, hex_value, category):
        return self.dao.update(color_id, name, hex_value, category)

    def delete(self, color_id):
        return self.dao.delete(color_id)

class CostEstimateService:
    def __init__(self, db):
        self.dao = CostEstimateDAO(db)

    def get(self, cost_estimate_id):
        return self.dao.get(cost_estimate_id)

    def all(self):
        return self.dao.all()

    def create(self, total_amount=None, currency=None, net_amount=None, operating_cost=None, admin_cost=None, business_expenses=None, overhead_percent=None, overhead_amount=None, markup_percent=None, markup_amount=None, notes=None, created_at=None, updated_at=None, created_by=None, updated_by=None):
        return self.dao.create(total_amount, currency, net_amount, operating_cost, admin_cost, business_expenses, overhead_percent, overhead_amount, markup_percent, markup_amount, notes, created_at, updated_at, created_by, updated_by)

    def update(self, cost_estimate_id, total_amount, currency, net_amount, operating_cost, admin_cost, business_expenses, overhead_percent, overhead_amount, markup_percent, markup_amount, notes, created_at, updated_at, created_by, updated_by):
        return self.dao.update(cost_estimate_id, total_amount, currency, net_amount, operating_cost, admin_cost, business_expenses, overhead_percent, overhead_amount, markup_percent, markup_amount, notes, created_at, updated_at, created_by, updated_by)

    def delete(self, cost_estimate_id):
        return self.dao.delete(cost_estimate_id)

class CostEstimateItemService:
    def __init__(self, db):
        self.dao = CostEstimateItemDAO(db)

    def get(self, cost_estimate_item_id):
        return self.dao.get(cost_estimate_item_id)

    def all(self):
        return self.dao.all()

    def create(self, cost_estimate_id=None, item_name=None, item_description=None, item_category=None, unit=None, quantity=None, unit_cost=None, line_total=None):
        return self.dao.create(cost_estimate_id, item_name, item_description, item_category, unit, quantity, unit_cost, line_total)

    def update(self, cost_estimate_item_id, cost_estimate_id, item_name, item_description, item_category, unit, quantity, unit_cost, line_total):
        return self.dao.update(cost_estimate_item_id, cost_estimate_id, item_name, item_description, item_category, unit, quantity, unit_cost, line_total)

    def delete(self, cost_estimate_item_id):
        return self.dao.delete(cost_estimate_item_id)

class CustomerBusinessesService:
    def __init__(self, db):
        self.dao = CustomerBusinessesDAO(db)

    def get(self, business_id):
        return self.dao.get(business_id)

    def all(self):
        return self.dao.all()

    def create(self, business_name=None, business_status=None, area_id=None, site_id=None, create_date=None):
        return self.dao.create(business_name, business_status, area_id, site_id, create_date)

    def update(self, business_id, business_name, business_status, area_id, site_id, create_date):
        return self.dao.update(business_id, business_name, business_status, area_id, site_id, create_date)

    def delete(self, business_id):
        return self.dao.delete(business_id)

class CustomerTypesService:
    def __init__(self, db):
        self.dao = CustomerTypesDAO(db)

    def get(self, type_id):
        return self.dao.get(type_id)

    def all(self):
        return self.dao.all()

    def create(self, type_name=None):
        return self.dao.create(type_name)

    def update(self, type_id, type_name):
        return self.dao.update(type_id, type_name)

    def delete(self, type_id):
        return self.dao.delete(type_id)

class CustomersService:
    def __init__(self, db):
        self.dao = CustomersDAO(db)

    def get(self, customer_id):
        return self.dao.get(customer_id)

    def all(self):
        return self.dao.all()

    def create(self, fullname=None, email_address=None, phone_number=None, status=None, main_contact_id=None, business_id=None, customer_type_id=None, create_date=None):
        return self.dao.create(fullname, email_address, phone_number, status, main_contact_id, business_id, customer_type_id, create_date)

    def update(self, customer_id, fullname, email_address, phone_number, status, main_contact_id, business_id, customer_type_id, create_date):
        return self.dao.update(customer_id, fullname, email_address, phone_number, status, main_contact_id, business_id, customer_type_id, create_date)

    def delete(self, customer_id):
        return self.dao.delete(customer_id)

class IssueItemService:
    def __init__(self, db):
        self.dao = IssueItemDAO(db)

    def get(self, issue_item_id):
        return self.dao.get(issue_item_id)

    def all(self):
        return self.dao.all()

    def create(self, issue_id=None, item_title=None, item_description=None, category=None, item_status=None, assigned_to=None, assigned_date=None, completed_date=None, priority=None, estimated_hours=None, actual_hours=None, created_at=None, updated_at=None, created_by=None, updated_by=None):
        return self.dao.create(issue_id, item_title, item_description, category, item_status, assigned_to, assigned_date, completed_date, priority, estimated_hours, actual_hours, created_at, updated_at, created_by, updated_by)

    def update(self, issue_item_id, issue_id, item_title, item_description, category, item_status, assigned_to, assigned_date, completed_date, priority, estimated_hours, actual_hours, created_at, updated_at, created_by, updated_by):
        return self.dao.update(issue_item_id, issue_id, item_title, item_description, category, item_status, assigned_to, assigned_date, completed_date, priority, estimated_hours, actual_hours, created_at, updated_at, created_by, updated_by)

    def delete(self, issue_item_id):
        return self.dao.delete(issue_item_id)

class IssuesService:
    def __init__(self, db):
        self.dao = IssuesDAO(db)

    def get(self, issue_id):
        return self.dao.get(issue_id)

    def all(self):
        return self.dao.all()

    def create(self, issue_title=None, issue_description=None, issue_date=None, issue_owner=None, issue_status=None, issue_calendar=None):
        return self.dao.create(issue_title, issue_description, issue_date, issue_owner, issue_status, issue_calendar)

    def update(self, issue_id, issue_title, issue_description, issue_date, issue_owner, issue_status, issue_calendar):
        return self.dao.update(issue_id, issue_title, issue_description, issue_date, issue_owner, issue_status, issue_calendar)

    def delete(self, issue_id):
        return self.dao.delete(issue_id)

class PermissionService:
    def __init__(self, db):
        self.dao = PermissionDAO(db)

    def get(self, permission_id):
        return self.dao.get(permission_id)

    def all(self):
        return self.dao.all()

    def create(self, permission_name=None, permission_description=None, group_id=None):
        return self.dao.create(permission_name, permission_description, group_id)

    def update(self, permission_id, permission_name, permission_description, group_id):
        return self.dao.update(permission_id, permission_name, permission_description, group_id)

    def delete(self, permission_id):
        return self.dao.delete(permission_id)

class PermissionGroupService:
    def __init__(self, db):
        self.dao = PermissionGroupDAO(db)

    def get(self, group_id):
        return self.dao.get(group_id)

    def all(self):
        return self.dao.all()

    def create(self, group_name=None, group_description=None):
        return self.dao.create(group_name, group_description)

    def update(self, group_id, group_name, group_description):
        return self.dao.update(group_id, group_name, group_description)

    def delete(self, group_id):
        return self.dao.delete(group_id)

class PriorityListService:
    def __init__(self, db):
        self.dao = PriorityListDAO(db)

    def get(self, priority_id):
        return self.dao.get(priority_id)

    def all(self):
        return self.dao.all()

    def create(self, priority_name=None):
        return self.dao.create(priority_name)

    def update(self, priority_id, priority_name):
        return self.dao.update(priority_id, priority_name)

    def delete(self, priority_id):
        return self.dao.delete(priority_id)

class ProjectService:
    def __init__(self, db):
        self.dao = ProjectDAO(db)

    def get(self, project_id):
        return self.dao.get(project_id)

    def all(self):
        return self.dao.all()

    def create(self, project=None, description=None, create_date=None, update_date=None, updated_by=None, calendar_id=None, color_id=None, user_id=None, archive_id=None, team_id=None, current_status_id=None, issue_id=None, user_role_id=None, type_id=None, location_id=None, schematics_id=None, cost_estimate_id=None, budget_id=None, diviation_exist=None, priority_id=None):
        return self.dao.create(project, description, create_date, update_date, updated_by, calendar_id, color_id, user_id, archive_id, team_id, current_status_id, issue_id, user_role_id, type_id, location_id, schematics_id, cost_estimate_id, budget_id, diviation_exist, priority_id)

    def update(self, project_id, project, description, create_date, update_date, updated_by, calendar_id, color_id, user_id, archive_id, team_id, current_status_id, issue_id, user_role_id, type_id, location_id, schematics_id, cost_estimate_id, budget_id, diviation_exist, priority_id):
        return self.dao.update(project_id, project, description, create_date, update_date, updated_by, calendar_id, color_id, user_id, archive_id, team_id, current_status_id, issue_id, user_role_id, type_id, location_id, schematics_id, cost_estimate_id, budget_id, diviation_exist, priority_id)

    def delete(self, project_id):
        return self.dao.delete(project_id)

class ProjectArchiveService:
    def __init__(self, db):
        self.dao = ProjectArchiveDAO(db)

    def get(self, archive_id):
        return self.dao.get(archive_id)

    def all(self):
        return self.dao.all()

    def create(self, archived=None, archive_date=None):
        return self.dao.create(archived, archive_date)

    def update(self, archive_id, archived, archive_date):
        return self.dao.update(archive_id, archived, archive_date)

    def delete(self, archive_id):
        return self.dao.delete(archive_id)

class ProjectStatusService:
    def __init__(self, db):
        self.dao = ProjectStatusDAO(db)

    def get(self, status_id):
        return self.dao.get(status_id)

    def all(self):
        return self.dao.all()

    def create(self, status_name=None, status_priority=None):
        return self.dao.create(status_name, status_priority)

    def update(self, status_id, status_name, status_priority):
        return self.dao.update(status_id, status_name, status_priority)

    def delete(self, status_id):
        return self.dao.delete(status_id)

class ProjectTypeService:
    def __init__(self, db):
        self.dao = ProjectTypeDAO(db)

    def get(self, type_id):
        return self.dao.get(type_id)

    def all(self):
        return self.dao.all()

    def create(self, type_name=None, type_description=None):
        return self.dao.create(type_name, type_description)

    def update(self, type_id, type_name, type_description):
        return self.dao.update(type_id, type_name, type_description)

    def delete(self, type_id):
        return self.dao.delete(type_id)

class RoleService:
    def __init__(self, db):
        self.dao = RoleDAO(db)

    def get(self, role_id):
        return self.dao.get(role_id)

    def all(self):
        return self.dao.all()

    def create(self, role_name=None, role_description=None):
        return self.dao.create(role_name, role_description)

    def update(self, role_id, role_name, role_description):
        return self.dao.update(role_id, role_name, role_description)

    def delete(self, role_id):
        return self.dao.delete(role_id)

class RolePermissionMapService:
    def __init__(self, db):
        self.dao = RolePermissionMapDAO(db)

    def get(self, rpm_id):
        return self.dao.get(rpm_id)

    def all(self):
        return self.dao.all()

    def create(self, role_id=None, permission_id=None):
        return self.dao.create(role_id, permission_id)

    def update(self, rpm_id, role_id, permission_id):
        return self.dao.update(rpm_id, role_id, permission_id)

    def delete(self, rpm_id):
        return self.dao.delete(rpm_id)

class RolePermissionsService:
    def __init__(self, db):
        self.dao = RolePermissionsDAO(db)

    def get(self, permission_id):
        return self.dao.get(permission_id)

    def all(self):
        return self.dao.all()

    def create(self, permission_name=None, permission_level=None, permission_description=None):
        return self.dao.create(permission_name, permission_level, permission_description)

    def update(self, permission_id, permission_name, permission_level, permission_description):
        return self.dao.update(permission_id, permission_name, permission_level, permission_description)

    def delete(self, permission_id):
        return self.dao.delete(permission_id)

class SchematicsService:
    def __init__(self, db):
        self.dao = SchematicsDAO(db)

    def get(self, schematics_id):
        return self.dao.get(schematics_id)

    def all(self):
        return self.dao.all()

    def create(self, schematics_path=None, schematics_notes=None, schematics_create_date=None, schematics_update_date=None, schematics_uploaded_by=None, schematics_modified_by=None, schematics_owner=None, schematics_customer=None, schematics_validated=None, schematics_validated_by=None, schematics_validated_date=None):
        return self.dao.create(schematics_path, schematics_notes, schematics_create_date, schematics_update_date, schematics_uploaded_by, schematics_modified_by, schematics_owner, schematics_customer, schematics_validated, schematics_validated_by, schematics_validated_date)

    def update(self, schematics_id, schematics_path, schematics_notes, schematics_create_date, schematics_update_date, schematics_uploaded_by, schematics_modified_by, schematics_owner, schematics_customer, schematics_validated, schematics_validated_by, schematics_validated_date):
        return self.dao.update(schematics_id, schematics_path, schematics_notes, schematics_create_date, schematics_update_date, schematics_uploaded_by, schematics_modified_by, schematics_owner, schematics_customer, schematics_validated, schematics_validated_by, schematics_validated_date)

    def delete(self, schematics_id):
        return self.dao.delete(schematics_id)

class SiteService:
    def __init__(self, db):
        self.dao = SiteDAO(db)

    def get(self, site_id):
        return self.dao.get(site_id)

    def all(self):
        return self.dao.all()

    def create(self, site_type=None, scale=None, special_alerts=None, entrepreneur=None, site_manager=None, site_office=None, entrance_key_required=None, cevilians_on_sie=None, personel_on_site=None, courses_required=None, ID06_required=None, enlistment_on_site=None, special_equipment_required=None, free_field_1=None, free_field_2=None, free_field_3=None, free_field_4=None, free_field_5=None, create_date=None, updated_at=None, created_by=None, updated_by=None):
        return self.dao.create(site_type, scale, special_alerts, entrepreneur, site_manager, site_office, entrance_key_required, cevilians_on_sie, personel_on_site, courses_required, ID06_required, enlistment_on_site, special_equipment_required, free_field_1, free_field_2, free_field_3, free_field_4, free_field_5, create_date, updated_at, created_by, updated_by)

    def update(self, site_id, site_type, scale, special_alerts, entrepreneur, site_manager, site_office, entrance_key_required, cevilians_on_sie, personel_on_site, courses_required, ID06_required, enlistment_on_site, special_equipment_required, free_field_1, free_field_2, free_field_3, free_field_4, free_field_5, create_date, updated_at, created_by, updated_by):
        return self.dao.update(site_id, site_type, scale, special_alerts, entrepreneur, site_manager, site_office, entrance_key_required, cevilians_on_sie, personel_on_site, courses_required, ID06_required, enlistment_on_site, special_equipment_required, free_field_1, free_field_2, free_field_3, free_field_4, free_field_5, create_date, updated_at, created_by, updated_by)

    def delete(self, site_id):
        return self.dao.delete(site_id)

class SiteTypesService:
    def __init__(self, db):
        self.dao = SiteTypesDAO(db)

    def get(self, type_id):
        return self.dao.get(type_id)

    def all(self):
        return self.dao.all()

    def create(self, type_name=None):
        return self.dao.create(type_name)

    def update(self, type_id, type_name):
        return self.dao.update(type_id, type_name)

    def delete(self, type_id):
        return self.dao.delete(type_id)

class TeamService:
    def __init__(self, db):
        self.dao = TeamDAO(db)

    def get(self, team_id):
        return self.dao.get(team_id)

    def all(self):
        return self.dao.all()

    def create(self, team_name=None, created_date=None, description=None, area_id=None):
        return self.dao.create(team_name, created_date, description, area_id)

    def update(self, team_id, team_name, created_date, description, area_id):
        return self.dao.update(team_id, team_name, created_date, description, area_id)

    def delete(self, team_id):
        return self.dao.delete(team_id)

class UserService:
    def __init__(self, db):
        self.dao = UserDAO(db)

    def get(self, user_id):
        return self.dao.get(user_id)

    def all(self):
        return self.dao.all()

    def create(self, username=None, password=None, email_address=None, created_at=None, team_id=None, is_auth=None, auth_date=None, auth_token_id=None):
        return self.dao.create(username, password, email_address, created_at, team_id, is_auth, auth_date, auth_token_id)

    def update(self, user_id, username, password, email_address, created_at, team_id, is_auth, auth_date, auth_token_id):
        return self.dao.update(user_id, username, password, email_address, created_at, team_id, is_auth, auth_date, auth_token_id)

    def delete(self, user_id):
        return self.dao.delete(user_id)

class UserRoleMapService:
    def __init__(self, db):
        self.dao = UserRoleMapDAO(db)

    def get(self, urm_id):
        return self.dao.get(urm_id)

    def all(self):
        return self.dao.all()

    def create(self, user_id=None, role_id=None):
        return self.dao.create(user_id, role_id)

    def update(self, urm_id, user_id, role_id):
        return self.dao.update(urm_id, user_id, role_id)

    def delete(self, urm_id):
        return self.dao.delete(urm_id)
