# DAO stubs generated from C:\Users\sebas\Documents\Kalkyl\app\database\planet_planner.sqlite

class AreaDAO:
    def __init__(self, db):
        self.db = db

    def get(self, area_id):
        return self.db.execute(
            "SELECT * FROM area WHERE area_id=?", (area_id,)
        ).fetchone()

    def all(self):
        return self.db.execute(
            "SELECT * FROM area"
        ).fetchall()

    def create(self, area_name, area_type_id, region, country, postal_code, latitude, longitude):
        cur = self.db.cursor()
        cur.execute(
            "INSERT INTO area (area_name, area_type_id, region, country, postal_code, latitude, longitude) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (area_name, area_type_id, region, country, postal_code, latitude, longitude)
        )
        self.db.commit()
        return cur.lastrowid

    def update(self, area_id, area_name, area_type_id, region, country, postal_code, latitude, longitude):
        self.db.execute(
            "UPDATE area SET area_name=?, area_type_id=?, region=?, country=?, postal_code=?, latitude=?, longitude=? WHERE area_id=?",
            (area_name, area_type_id, region, country, postal_code, latitude, longitude, area_id)
        )
        self.db.commit()

    def delete(self, area_id):
        self.db.execute(
            "DELETE FROM area WHERE area_id=?",
            (area_id,)
        )
        self.db.commit()

class AreaTypesDAO:
    def __init__(self, db):
        self.db = db

    def get(self, area_type_id):
        return self.db.execute(
            "SELECT * FROM area_types WHERE area_type_id=?", (area_type_id,)
        ).fetchone()

    def all(self):
        return self.db.execute(
            "SELECT * FROM area_types"
        ).fetchall()

    def create(self, area_type):
        cur = self.db.cursor()
        cur.execute(
            "INSERT INTO area_types (area_type) VALUES (?)",
            (area_type,)
        )
        self.db.commit()
        return cur.lastrowid

    def update(self, area_type_id, area_type):
        self.db.execute(
            "UPDATE area_types SET area_type=? WHERE area_type_id=?",
            (area_type, area_type_id)
        )
        self.db.commit()

    def delete(self, area_type_id):
        self.db.execute(
            "DELETE FROM area_types WHERE area_type_id=?",
            (area_type_id,)
        )
        self.db.commit()

class AuthTokensDAO:
    def __init__(self, db):
        self.db = db

    def get(self, id):
        return self.db.execute(
            "SELECT * FROM auth_tokens WHERE id=?", (id,)
        ).fetchone()

    def all(self):
        return self.db.execute(
            "SELECT * FROM auth_tokens"
        ).fetchall()

    def create(self, user_id, token, expires_at, created_at):
        cur = self.db.cursor()
        cur.execute(
            "INSERT INTO auth_tokens (user_id, token, expires_at, created_at) VALUES (?, ?, ?, ?)",
            (user_id, token, expires_at, created_at)
        )
        self.db.commit()
        return cur.lastrowid

    def update(self, id, user_id, token, expires_at, created_at):
        self.db.execute(
            "UPDATE auth_tokens SET user_id=?, token=?, expires_at=?, created_at=? WHERE id=?",
            (user_id, token, expires_at, created_at, id)
        )
        self.db.commit()

    def delete(self, id):
        self.db.execute(
            "DELETE FROM auth_tokens WHERE id=?",
            (id,)
        )
        self.db.commit()

class BudgetDAO:
    def __init__(self, db):
        self.db = db

    def get(self, budget_id):
        return self.db.execute(
            "SELECT * FROM budget WHERE budget_id=?", (budget_id,)
        ).fetchone()

    def all(self):
        return self.db.execute(
            "SELECT * FROM budget"
        ).fetchall()

    def create(self, total_amount, currency, expected_revenue, expected_profit, fixed_costs, variable_costs, notes, created_at, updated_at, created_by, updated_by):
        cur = self.db.cursor()
        cur.execute(
            "INSERT INTO budget (total_amount, currency, expected_revenue, expected_profit, fixed_costs, variable_costs, notes, created_at, updated_at, created_by, updated_by) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (total_amount, currency, expected_revenue, expected_profit, fixed_costs, variable_costs, notes, created_at, updated_at, created_by, updated_by)
        )
        self.db.commit()
        return cur.lastrowid

    def update(self, budget_id, total_amount, currency, expected_revenue, expected_profit, fixed_costs, variable_costs, notes, created_at, updated_at, created_by, updated_by):
        self.db.execute(
            "UPDATE budget SET total_amount=?, currency=?, expected_revenue=?, expected_profit=?, fixed_costs=?, variable_costs=?, notes=?, created_at=?, updated_at=?, created_by=?, updated_by=? WHERE budget_id=?",
            (total_amount, currency, expected_revenue, expected_profit, fixed_costs, variable_costs, notes, created_at, updated_at, created_by, updated_by, budget_id)
        )
        self.db.commit()

    def delete(self, budget_id):
        self.db.execute(
            "DELETE FROM budget WHERE budget_id=?",
            (budget_id,)
        )
        self.db.commit()

class BudgetArchiveDAO:
    def __init__(self, db):
        self.db = db

    def get(self, budget_archive_id):
        return self.db.execute(
            "SELECT * FROM budget_archive WHERE budget_archive_id=?", (budget_archive_id,)
        ).fetchone()

    def all(self):
        return self.db.execute(
            "SELECT * FROM budget_archive"
        ).fetchall()

    def create(self, source_budget_id, name, description, version, total_amount, currency, expected_revenue, expected_profit, fixed_costs, variable_costs, notes, archived_at, archived_by):
        cur = self.db.cursor()
        cur.execute(
            "INSERT INTO budget_archive (source_budget_id, name, description, version, total_amount, currency, expected_revenue, expected_profit, fixed_costs, variable_costs, notes, archived_at, archived_by) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (source_budget_id, name, description, version, total_amount, currency, expected_revenue, expected_profit, fixed_costs, variable_costs, notes, archived_at, archived_by)
        )
        self.db.commit()
        return cur.lastrowid

    def update(self, budget_archive_id, source_budget_id, name, description, version, total_amount, currency, expected_revenue, expected_profit, fixed_costs, variable_costs, notes, archived_at, archived_by):
        self.db.execute(
            "UPDATE budget_archive SET source_budget_id=?, name=?, description=?, version=?, total_amount=?, currency=?, expected_revenue=?, expected_profit=?, fixed_costs=?, variable_costs=?, notes=?, archived_at=?, archived_by=? WHERE budget_archive_id=?",
            (source_budget_id, name, description, version, total_amount, currency, expected_revenue, expected_profit, fixed_costs, variable_costs, notes, archived_at, archived_by, budget_archive_id)
        )
        self.db.commit()

    def delete(self, budget_archive_id):
        self.db.execute(
            "DELETE FROM budget_archive WHERE budget_archive_id=?",
            (budget_archive_id,)
        )
        self.db.commit()

class BudgetItemDAO:
    def __init__(self, db):
        self.db = db

    def get(self, budget_item_id):
        return self.db.execute(
            "SELECT * FROM budget_item WHERE budget_item_id=?", (budget_item_id,)
        ).fetchone()

    def all(self):
        return self.db.execute(
            "SELECT * FROM budget_item"
        ).fetchall()

    def create(self, budget_id, description, unit_cost, line_total, budget_category_id=None):
        cur = self.db.cursor()
        cur.execute(
            "INSERT INTO budget_item (budget_id, description, unit_cost, line_total, budget_category_id) VALUES (?, ?, ?, ?, ?)",
            (budget_id, description, unit_cost, line_total, budget_category_id)
        )
        self.db.commit()
        return cur.lastrowid

    def update(self, budget_item_id, budget_id, description, unit_cost, line_total, budget_category_id=None):
        self.db.execute(
            "UPDATE budget_item SET budget_id=?, description=?, unit_cost=?, line_total=?, budget_category_id=? WHERE budget_item_id=?",
            (budget_id, description, unit_cost, line_total, budget_category_id, budget_item_id)
        )
        self.db.commit()

    def delete(self, budget_item_id):
        self.db.execute(
            "DELETE FROM budget_item WHERE budget_item_id=?",
            (budget_item_id,)
        )
        self.db.commit()

class CacheDAO:
    def __init__(self, db):
        self.db = db

    def get(self, key):
        return self.db.execute(
            "SELECT * FROM cache WHERE key=?", (key,)
        ).fetchone()

    def all(self):
        return self.db.execute(
            "SELECT * FROM cache"
        ).fetchall()

    def create(self, value, expires):
        cur = self.db.cursor()
        cur.execute(
            "INSERT INTO cache (value, expires) VALUES (?, ?)",
            (value, expires)
        )
        self.db.commit()
        return cur.lastrowid

    def update(self, key, value, expires):
        self.db.execute(
            "UPDATE cache SET value=?, expires=? WHERE key=?",
            (value, expires, key)
        )
        self.db.commit()

    def delete(self, key):
        self.db.execute(
            "DELETE FROM cache WHERE key=?",
            (key,)
        )
        self.db.commit()

class CalendarDAO:
    def __init__(self, db):
        self.db = db

    def get(self, calendar_id):
        return self.db.execute(
            "SELECT * FROM calendar WHERE calendar_id=?", (calendar_id,)
        ).fetchone()

    def all(self):
        return self.db.execute(
            "SELECT * FROM calendar"
        ).fetchall()

    def create(self, create_date, update_date, calendar_date, type_id, updated_by, created_by):
        cur = self.db.cursor()
        cur.execute(
            "INSERT INTO calendar (create_date, update_date, calendar_date, type_id, updated_by, created_by) VALUES (?, ?, ?, ?, ?, ?)",
            (create_date, update_date, calendar_date, type_id, updated_by, created_by)
        )
        self.db.commit()
        return cur.lastrowid

    def update(self, calendar_id, create_date, update_date, calendar_date, type_id, updated_by, created_by):
        self.db.execute(
            "UPDATE calendar SET create_date=?, update_date=?, calendar_date=?, type_id=?, updated_by=?, created_by=? WHERE calendar_id=?",
            (create_date, update_date, calendar_date, type_id, updated_by, created_by, calendar_id)
        )
        self.db.commit()

    def delete(self, calendar_id):
        self.db.execute(
            "DELETE FROM calendar WHERE calendar_id=?",
            (calendar_id,)
        )
        self.db.commit()

class CalendarTypesDAO:
    def __init__(self, db):
        self.db = db

    def get(self, type_id):
        return self.db.execute(
            "SELECT * FROM calendar_types WHERE type_id=?", (type_id,)
        ).fetchone()

    def all(self):
        return self.db.execute(
            "SELECT * FROM calendar_types"
        ).fetchall()

    def create(self, type_name, type_description):
        cur = self.db.cursor()
        cur.execute(
            "INSERT INTO calendar_types (type_name, type_description) VALUES (?, ?)",
            (type_name, type_description)
        )
        self.db.commit()
        return cur.lastrowid

    def update(self, type_id, type_name, type_description):
        self.db.execute(
            "UPDATE calendar_types SET type_name=?, type_description=? WHERE type_id=?",
            (type_name, type_description, type_id)
        )
        self.db.commit()

    def delete(self, type_id):
        self.db.execute(
            "DELETE FROM calendar_types WHERE type_id=?",
            (type_id,)
        )
        self.db.commit()

class ColorDAO:
    def __init__(self, db):
        self.db = db

    def get(self, color_id):
        return self.db.execute(
            "SELECT * FROM color WHERE color_id=?", (color_id,)
        ).fetchone()

    def all(self):
        return self.db.execute(
            "SELECT * FROM color"
        ).fetchall()

    def create(self, name, hex_value, category):
        cur = self.db.cursor()
        cur.execute(
            "INSERT INTO color (name, hex_value, category) VALUES (?, ?, ?)",
            (name, hex_value, category)
        )
        self.db.commit()
        return cur.lastrowid

    def update(self, color_id, name, hex_value, category):
        self.db.execute(
            "UPDATE color SET name=?, hex_value=?, category=? WHERE color_id=?",
            (name, hex_value, category, color_id)
        )
        self.db.commit()

    def delete(self, color_id):
        self.db.execute(
            "DELETE FROM color WHERE color_id=?",
            (color_id,)
        )
        self.db.commit()

class CostEstimateDAO:
    def __init__(self, db):
        self.db = db

    def get(self, cost_estimate_id):
        return self.db.execute(
            "SELECT * FROM cost_estimate WHERE cost_estimate_id=?", (cost_estimate_id,)
        ).fetchone()

    def all(self):
        return self.db.execute(
            "SELECT * FROM cost_estimate"
        ).fetchall()

    def create(self, total_amount, currency, net_amount, operating_cost, admin_cost, business_expenses, overhead_percent, overhead_amount, markup_percent, markup_amount, notes, created_at, updated_at, created_by, updated_by):
        cur = self.db.cursor()
        cur.execute(
            "INSERT INTO cost_estimate (total_amount, currency, net_amount, operating_cost, admin_cost, business_expenses, overhead_percent, overhead_amount, markup_percent, markup_amount, notes, created_at, updated_at, created_by, updated_by) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (total_amount, currency, net_amount, operating_cost, admin_cost, business_expenses, overhead_percent, overhead_amount, markup_percent, markup_amount, notes, created_at, updated_at, created_by, updated_by)
        )
        self.db.commit()
        return cur.lastrowid

    def update(self, cost_estimate_id, total_amount, currency, net_amount, operating_cost, admin_cost, business_expenses, overhead_percent, overhead_amount, markup_percent, markup_amount, notes, created_at, updated_at, created_by, updated_by):
        self.db.execute(
            "UPDATE cost_estimate SET total_amount=?, currency=?, net_amount=?, operating_cost=?, admin_cost=?, business_expenses=?, overhead_percent=?, overhead_amount=?, markup_percent=?, markup_amount=?, notes=?, created_at=?, updated_at=?, created_by=?, updated_by=? WHERE cost_estimate_id=?",
            (total_amount, currency, net_amount, operating_cost, admin_cost, business_expenses, overhead_percent, overhead_amount, markup_percent, markup_amount, notes, created_at, updated_at, created_by, updated_by, cost_estimate_id)
        )
        self.db.commit()

    def delete(self, cost_estimate_id):
        self.db.execute(
            "DELETE FROM cost_estimate WHERE cost_estimate_id=?",
            (cost_estimate_id,)
        )
        self.db.commit()

class CostEstimateItemDAO:
    def __init__(self, db):
        self.db = db

    def get(self, cost_estimate_item_id):
        return self.db.execute(
            "SELECT * FROM cost_estimate_item WHERE cost_estimate_item_id=?", (cost_estimate_item_id,)
        ).fetchone()

    def all(self):
        return self.db.execute(
            "SELECT * FROM cost_estimate_item"
        ).fetchall()

    def create(self, cost_estimate_id, item_name, item_description, item_category, unit, quantity, unit_cost, line_total):
        cur = self.db.cursor()
        cur.execute(
            "INSERT INTO cost_estimate_item (cost_estimate_id, item_name, item_description, item_category, unit, quantity, unit_cost, line_total) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (cost_estimate_id, item_name, item_description, item_category, unit, quantity, unit_cost, line_total)
        )
        self.db.commit()
        return cur.lastrowid

    def update(self, cost_estimate_item_id, cost_estimate_id, item_name, item_description, item_category, unit, quantity, unit_cost, line_total):
        self.db.execute(
            "UPDATE cost_estimate_item SET cost_estimate_id=?, item_name=?, item_description=?, item_category=?, unit=?, quantity=?, unit_cost=?, line_total=? WHERE cost_estimate_item_id=?",
            (cost_estimate_id, item_name, item_description, item_category, unit, quantity, unit_cost, line_total, cost_estimate_item_id)
        )
        self.db.commit()

    def delete(self, cost_estimate_item_id):
        self.db.execute(
            "DELETE FROM cost_estimate_item WHERE cost_estimate_item_id=?",
            (cost_estimate_item_id,)
        )
        self.db.commit()

class CustomerBusinessesDAO:
    def __init__(self, db):
        self.db = db

    def get(self, business_id):
        return self.db.execute(
            "SELECT * FROM customer_businesses WHERE business_id=?", (business_id,)
        ).fetchone()

    def all(self):
        return self.db.execute(
            "SELECT * FROM customer_businesses"
        ).fetchall()

    def create(self, business_name, business_status, area_id, site_id, create_date):
        cur = self.db.cursor()
        cur.execute(
            "INSERT INTO customer_businesses (business_name, business_status, area_id, site_id, create_date) VALUES (?, ?, ?, ?, ?)",
            (business_name, business_status, area_id, site_id, create_date)
        )
        self.db.commit()
        return cur.lastrowid

    def update(self, business_id, business_name, business_status, area_id, site_id, create_date):
        self.db.execute(
            "UPDATE customer_businesses SET business_name=?, business_status=?, area_id=?, site_id=?, create_date=? WHERE business_id=?",
            (business_name, business_status, area_id, site_id, create_date, business_id)
        )
        self.db.commit()

    def delete(self, business_id):
        self.db.execute(
            "DELETE FROM customer_businesses WHERE business_id=?",
            (business_id,)
        )
        self.db.commit()

class CustomerTypesDAO:
    def __init__(self, db):
        self.db = db

    def get(self, type_id):
        return self.db.execute(
            "SELECT * FROM customer_types WHERE type_id=?", (type_id,)
        ).fetchone()

    def all(self):
        return self.db.execute(
            "SELECT * FROM customer_types"
        ).fetchall()

    def create(self, type_name):
        cur = self.db.cursor()
        cur.execute(
            "INSERT INTO customer_types (type_name) VALUES (?)",
            (type_name,)
        )
        self.db.commit()
        return cur.lastrowid

    def update(self, type_id, type_name):
        self.db.execute(
            "UPDATE customer_types SET type_name=? WHERE type_id=?",
            (type_name, type_id)
        )
        self.db.commit()

    def delete(self, type_id):
        self.db.execute(
            "DELETE FROM customer_types WHERE type_id=?",
            (type_id,)
        )
        self.db.commit()

class CustomersDAO:
    def __init__(self, db):
        self.db = db

    def get(self, customer_id):
        return self.db.execute(
            "SELECT * FROM customers WHERE customer_id=?", (customer_id,)
        ).fetchone()

    def all(self):
        return self.db.execute(
            "SELECT * FROM customers"
        ).fetchall()

    def create(self, fullname, email_address, phone_number, status, main_contact_id, business_id, customer_type_id, create_date):
        cur = self.db.cursor()
        cur.execute(
            "INSERT INTO customers (fullname, email_address, phone_number, status, main_contact_id, business_id, customer_type_id, create_date) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (fullname, email_address, phone_number, status, main_contact_id, business_id, customer_type_id, create_date)
        )
        self.db.commit()
        return cur.lastrowid

    def update(self, customer_id, fullname, email_address, phone_number, status, main_contact_id, business_id, customer_type_id, create_date):
        self.db.execute(
            "UPDATE customers SET fullname=?, email_address=?, phone_number=?, status=?, main_contact_id=?, business_id=?, customer_type_id=?, create_date=? WHERE customer_id=?",
            (fullname, email_address, phone_number, status, main_contact_id, business_id, customer_type_id, create_date, customer_id)
        )
        self.db.commit()

    def delete(self, customer_id):
        self.db.execute(
            "DELETE FROM customers WHERE customer_id=?",
            (customer_id,)
        )
        self.db.commit()

class IssueItemDAO:
    def __init__(self, db):
        self.db = db

    def get(self, issue_item_id):
        return self.db.execute(
            "SELECT * FROM issue_item WHERE issue_item_id=?", (issue_item_id,)
        ).fetchone()

    def all(self):
        return self.db.execute(
            "SELECT * FROM issue_item"
        ).fetchall()

    def create(self, issue_id, item_title, item_description, category, item_status, assigned_to, assigned_date, completed_date, priority, estimated_hours, actual_hours, created_at, updated_at, created_by, updated_by):
        cur = self.db.cursor()
        cur.execute(
            "INSERT INTO issue_item (issue_id, item_title, item_description, category, item_status, assigned_to, assigned_date, completed_date, priority, estimated_hours, actual_hours, created_at, updated_at, created_by, updated_by) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (issue_id, item_title, item_description, category, item_status, assigned_to, assigned_date, completed_date, priority, estimated_hours, actual_hours, created_at, updated_at, created_by, updated_by)
        )
        self.db.commit()
        return cur.lastrowid

    def update(self, issue_item_id, issue_id, item_title, item_description, category, item_status, assigned_to, assigned_date, completed_date, priority, estimated_hours, actual_hours, created_at, updated_at, created_by, updated_by):
        self.db.execute(
            "UPDATE issue_item SET issue_id=?, item_title=?, item_description=?, category=?, item_status=?, assigned_to=?, assigned_date=?, completed_date=?, priority=?, estimated_hours=?, actual_hours=?, created_at=?, updated_at=?, created_by=?, updated_by=? WHERE issue_item_id=?",
            (issue_id, item_title, item_description, category, item_status, assigned_to, assigned_date, completed_date, priority, estimated_hours, actual_hours, created_at, updated_at, created_by, updated_by, issue_item_id)
        )
        self.db.commit()

    def delete(self, issue_item_id):
        self.db.execute(
            "DELETE FROM issue_item WHERE issue_item_id=?",
            (issue_item_id,)
        )
        self.db.commit()

class IssuesDAO:
    def __init__(self, db):
        self.db = db

    def get(self, issue_id):
        return self.db.execute(
            "SELECT * FROM issues WHERE issue_id=?", (issue_id,)
        ).fetchone()

    def all(self):
        return self.db.execute(
            "SELECT * FROM issues"
        ).fetchall()

    def create(self, issue_title, issue_description, issue_date, issue_owner, issue_status, issue_calendar):
        cur = self.db.cursor()
        cur.execute(
            "INSERT INTO issues (issue_title, issue_description, issue_date, issue_owner, issue_status, issue_calendar) VALUES (?, ?, ?, ?, ?, ?)",
            (issue_title, issue_description, issue_date, issue_owner, issue_status, issue_calendar)
        )
        self.db.commit()
        return cur.lastrowid

    def update(self, issue_id, issue_title, issue_description, issue_date, issue_owner, issue_status, issue_calendar):
        self.db.execute(
            "UPDATE issues SET issue_title=?, issue_description=?, issue_date=?, issue_owner=?, issue_status=?, issue_calendar=? WHERE issue_id=?",
            (issue_title, issue_description, issue_date, issue_owner, issue_status, issue_calendar, issue_id)
        )
        self.db.commit()

    def delete(self, issue_id):
        self.db.execute(
            "DELETE FROM issues WHERE issue_id=?",
            (issue_id,)
        )
        self.db.commit()

class PermissionDAO:
    def __init__(self, db):
        self.db = db

    def get(self, permission_id):
        return self.db.execute(
            "SELECT * FROM permission WHERE permission_id=?", (permission_id,)
        ).fetchone()

    def all(self):
        return self.db.execute(
            "SELECT * FROM permission"
        ).fetchall()

    def create(self, permission_name, permission_description, group_id):
        cur = self.db.cursor()
        cur.execute(
            "INSERT INTO permission (permission_name, permission_description, group_id) VALUES (?, ?, ?)",
            (permission_name, permission_description, group_id)
        )
        self.db.commit()
        return cur.lastrowid

    def update(self, permission_id, permission_name, permission_description, group_id):
        self.db.execute(
            "UPDATE permission SET permission_name=?, permission_description=?, group_id=? WHERE permission_id=?",
            (permission_name, permission_description, group_id, permission_id)
        )
        self.db.commit()

    def delete(self, permission_id):
        self.db.execute(
            "DELETE FROM permission WHERE permission_id=?",
            (permission_id,)
        )
        self.db.commit()

class PermissionGroupDAO:
    def __init__(self, db):
        self.db = db

    def get(self, group_id):
        return self.db.execute(
            "SELECT * FROM permission_group WHERE group_id=?", (group_id,)
        ).fetchone()

    def all(self):
        return self.db.execute(
            "SELECT * FROM permission_group"
        ).fetchall()

    def create(self, group_name, group_description):
        cur = self.db.cursor()
        cur.execute(
            "INSERT INTO permission_group (group_name, group_description) VALUES (?, ?)",
            (group_name, group_description)
        )
        self.db.commit()
        return cur.lastrowid

    def update(self, group_id, group_name, group_description):
        self.db.execute(
            "UPDATE permission_group SET group_name=?, group_description=? WHERE group_id=?",
            (group_name, group_description, group_id)
        )
        self.db.commit()

    def delete(self, group_id):
        self.db.execute(
            "DELETE FROM permission_group WHERE group_id=?",
            (group_id,)
        )
        self.db.commit()

class PriorityListDAO:
    def __init__(self, db):
        self.db = db

    def get(self, priority_id):
        return self.db.execute(
            "SELECT * FROM priority_list WHERE priority_id=?", (priority_id,)
        ).fetchone()

    def all(self):
        return self.db.execute(
            "SELECT * FROM priority_list"
        ).fetchall()

    def create(self, priority_name):
        cur = self.db.cursor()
        cur.execute(
            "INSERT INTO priority_list (priority_name) VALUES (?)",
            (priority_name,)
        )
        self.db.commit()
        return cur.lastrowid

    def update(self, priority_id, priority_name):
        self.db.execute(
            "UPDATE priority_list SET priority_name=? WHERE priority_id=?",
            (priority_name, priority_id)
        )
        self.db.commit()

    def delete(self, priority_id):
        self.db.execute(
            "DELETE FROM priority_list WHERE priority_id=?",
            (priority_id,)
        )
        self.db.commit()

class ProjectDAO:

    def __init__(self, db):
        self.db = db
    
    def get(self, project_id):
        return self.db.execute(
            "SELECT * FROM project WHERE project_id=?", (project_id,)
        ).fetchone()

    def all(self):
        return self.db.execute(
            "SELECT * FROM project"
        ).fetchall()

    def create(self, project, description, create_date, update_date, updated_by, calendar_id, color_id, user_id, archive_id, team_id, current_status_id, issue_id, user_role_id, type_id, location_id, schematics_id, cost_estimate_id, budget_id, diviation_exist, priority_id):
        
        cur = self.db.cursor()
        cur.execute(
            "INSERT INTO project (project, description, create_date, update_date, updated_by, calendar_id, color_id, user_id, archive_id, team_id, current_status_id, issue_id, user_role_id, type_id, location_id, schematics_id, cost_estimate_id, budget_id, diviation_exist, priority_id) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (project, description, create_date, update_date, updated_by, calendar_id, color_id, user_id, archive_id, team_id, current_status_id, issue_id, user_role_id, type_id, location_id, schematics_id, cost_estimate_id, budget_id, diviation_exist, priority_id)
        )
        self.db.commit()
        return cur.lastrowid

    def update(self, project_id, project, description, create_date, update_date, updated_by, calendar_id, color_id, user_id, archive_id, team_id, current_status_id, issue_id, user_role_id, type_id, location_id, schematics_id, cost_estimate_id, budget_id, diviation_exist, priority_id):
        self.db.execute(
            "UPDATE project SET project=?, description=?, create_date=?, update_date=?, updated_by=?, calendar_id=?, color_id=?, user_id=?, archive_id=?, team_id=?, current_status_id=?, issue_id=?, user_role_id=?, type_id=?, location_id=?, schematics_id=?, cost_estimate_id=?, budget_id=?, diviation_exist=?, priority_id=? WHERE project_id=?",
            (project, description, create_date, update_date, updated_by, calendar_id, color_id, user_id, archive_id, team_id, current_status_id, issue_id, user_role_id, type_id, location_id, schematics_id, cost_estimate_id, budget_id, diviation_exist, priority_id, project_id)
        )
        self.db.commit()

    def delete(self, project_id):
        self.db.execute(
            "DELETE FROM project WHERE project_id=?",
            (project_id,)
        )
        self.db.commit()

class ProjectArchiveDAO:
    def __init__(self, db):
        self.db = db

    def get(self, archive_id):
        return self.db.execute(
            "SELECT * FROM project_archive WHERE archive_id=?", (archive_id,)
        ).fetchone()

    def all(self):
        return self.db.execute(
            "SELECT * FROM project_archive"
        ).fetchall()

    def create(self, archived, archive_date):
        cur = self.db.cursor()
        cur.execute(
            "INSERT INTO project_archive (archived, archive_date) VALUES (?, ?)",
            (archived, archive_date)
        )
        self.db.commit()
        return cur.lastrowid

    def update(self, archive_id, archived, archive_date):
        self.db.execute(
            "UPDATE project_archive SET archived=?, archive_date=? WHERE archive_id=?",
            (archived, archive_date, archive_id)
        )
        self.db.commit()

    def delete(self, archive_id):
        self.db.execute(
            "DELETE FROM project_archive WHERE archive_id=?",
            (archive_id,)
        )
        self.db.commit()

class ProjectStatusDAO:
    def __init__(self, db):
        self.db = db

    def get(self, status_id):
        return self.db.execute(
            "SELECT * FROM project_status WHERE status_id=?", (status_id,)
        ).fetchone()

    def all(self):
        return self.db.execute(
            "SELECT * FROM project_status"
        ).fetchall()

    def create(self, status_name, status_priority):
        cur = self.db.cursor()
        cur.execute(
            "INSERT INTO project_status (status_name, status_priority) VALUES (?, ?)",
            (status_name, status_priority)
        )
        self.db.commit()
        return cur.lastrowid

    def update(self, status_id, status_name, status_priority):
        self.db.execute(
            "UPDATE project_status SET status_name=?, status_priority=? WHERE status_id=?",
            (status_name, status_priority, status_id)
        )
        self.db.commit()

    def delete(self, status_id):
        self.db.execute(
            "DELETE FROM project_status WHERE status_id=?",
            (status_id,)
        )
        self.db.commit()

class ProjectTypeDAO:
    def __init__(self, db):
        self.db = db

    def get(self, type_id):
        return self.db.execute(
            "SELECT * FROM project_type WHERE type_id=?", (type_id,)
        ).fetchone()

    def all(self):
        return self.db.execute(
            "SELECT * FROM project_type"
        ).fetchall()

    def create(self, type_name, type_description):
        cur = self.db.cursor()
        cur.execute(
            "INSERT INTO project_type (type_name, type_description) VALUES (?, ?)",
            (type_name, type_description)
        )
        self.db.commit()
        return cur.lastrowid

    def update(self, type_id, type_name, type_description):
        self.db.execute(
            "UPDATE project_type SET type_name=?, type_description=? WHERE type_id=?",
            (type_name, type_description, type_id)
        )
        self.db.commit()

    def delete(self, type_id):
        self.db.execute(
            "DELETE FROM project_type WHERE type_id=?",
            (type_id,)
        )
        self.db.commit()

class RoleDAO:
    def __init__(self, db):
        self.db = db

    def get(self, role_id):
        return self.db.execute(
            "SELECT * FROM role WHERE role_id=?", (role_id,)
        ).fetchone()

    def all(self):
        return self.db.execute(
            "SELECT * FROM role"
        ).fetchall()

    def create(self, role_name, role_description):
        cur = self.db.cursor()
        cur.execute(
            "INSERT INTO role (role_name, role_description) VALUES (?, ?)",
            (role_name, role_description)
        )
        self.db.commit()
        return cur.lastrowid

    def update(self, role_id, role_name, role_description):
        self.db.execute(
            "UPDATE role SET role_name=?, role_description=? WHERE role_id=?",
            (role_name, role_description, role_id)
        )
        self.db.commit()

    def delete(self, role_id):
        self.db.execute(
            "DELETE FROM role WHERE role_id=?",
            (role_id,)
        )
        self.db.commit()

class RolePermissionMapDAO:
    def __init__(self, db):
        self.db = db

    def get(self, rpm_id):
        return self.db.execute(
            "SELECT * FROM role_permission_map WHERE rpm_id=?", (rpm_id,)
        ).fetchone()

    def all(self):
        return self.db.execute(
            "SELECT * FROM role_permission_map"
        ).fetchall()

    def create(self, role_id, permission_id):
        cur = self.db.cursor()
        cur.execute(
            "INSERT INTO role_permission_map (role_id, permission_id) VALUES (?, ?)",
            (role_id, permission_id)
        )
        self.db.commit()
        return cur.lastrowid

    def update(self, rpm_id, role_id, permission_id):
        self.db.execute(
            "UPDATE role_permission_map SET role_id=?, permission_id=? WHERE rpm_id=?",
            (role_id, permission_id, rpm_id)
        )
        self.db.commit()

    def delete(self, rpm_id):
        self.db.execute(
            "DELETE FROM role_permission_map WHERE rpm_id=?",
            (rpm_id,)
        )
        self.db.commit()

class RolePermissionsDAO:
    def __init__(self, db):
        self.db = db

    def get(self, permission_id):
        return self.db.execute(
            "SELECT * FROM role_permissions WHERE permission_id=?", (permission_id,)
        ).fetchone()

    def all(self):
        return self.db.execute(
            "SELECT * FROM role_permissions"
        ).fetchall()

    def create(self, permission_name, permission_level, permission_description):
        cur = self.db.cursor()
        cur.execute(
            "INSERT INTO role_permissions (permission_name, permission_level, permission_description) VALUES (?, ?, ?)",
            (permission_name, permission_level, permission_description)
        )
        self.db.commit()
        return cur.lastrowid

    def update(self, permission_id, permission_name, permission_level, permission_description):
        self.db.execute(
            "UPDATE role_permissions SET permission_name=?, permission_level=?, permission_description=? WHERE permission_id=?",
            (permission_name, permission_level, permission_description, permission_id)
        )
        self.db.commit()

    def delete(self, permission_id):
        self.db.execute(
            "DELETE FROM role_permissions WHERE permission_id=?",
            (permission_id,)
        )
        self.db.commit()

class SchematicsDAO:
    def __init__(self, db):
        self.db = db

    def get(self, schematics_id):
        return self.db.execute(
            "SELECT * FROM schematics WHERE schematics_id=?", (schematics_id,)
        ).fetchone()

    def all(self):
        return self.db.execute(
            "SELECT * FROM schematics"
        ).fetchall()

    def create(self, schematics_path, schematics_notes, schematics_create_date, schematics_update_date, schematics_uploaded_by, schematics_modified_by, schematics_owner, schematics_customer, schematics_validated, schematics_validated_by, schematics_validated_date):
        cur = self.db.cursor()
        cur.execute(
            "INSERT INTO schematics (schematics_path, schematics_notes, schematics_create_date, schematics_update_date, schematics_uploaded_by, schematics_modified_by, schematics_owner, schematics_customer, schematics_validated, schematics_validated_by, schematics_validated_date) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (schematics_path, schematics_notes, schematics_create_date, schematics_update_date, schematics_uploaded_by, schematics_modified_by, schematics_owner, schematics_customer, schematics_validated, schematics_validated_by, schematics_validated_date)
        )
        self.db.commit()
        return cur.lastrowid

    def update(self, schematics_id, schematics_path, schematics_notes, schematics_create_date, schematics_update_date, schematics_uploaded_by, schematics_modified_by, schematics_owner, schematics_customer, schematics_validated, schematics_validated_by, schematics_validated_date):
        self.db.execute(
            "UPDATE schematics SET schematics_path=?, schematics_notes=?, schematics_create_date=?, schematics_update_date=?, schematics_uploaded_by=?, schematics_modified_by=?, schematics_owner=?, schematics_customer=?, schematics_validated=?, schematics_validated_by=?, schematics_validated_date=? WHERE schematics_id=?",
            (schematics_path, schematics_notes, schematics_create_date, schematics_update_date, schematics_uploaded_by, schematics_modified_by, schematics_owner, schematics_customer, schematics_validated, schematics_validated_by, schematics_validated_date, schematics_id)
        )
        self.db.commit()

    def delete(self, schematics_id):
        self.db.execute(
            "DELETE FROM schematics WHERE schematics_id=?",
            (schematics_id,)
        )
        self.db.commit()

class SiteDAO:
    def __init__(self, db):
        self.db = db

    def get(self, site_id):
        return self.db.execute(
            "SELECT * FROM site WHERE site_id=?", (site_id,)
        ).fetchone()

    def all(self):
        return self.db.execute(
            "SELECT * FROM site"
        ).fetchall()

    def create(self, site_type, scale, special_alerts, entrepreneur, site_manager, site_office, entrance_key_required, cevilians_on_sie, personel_on_site, courses_required, ID06_required, enlistment_on_site, special_equipment_required, free_field_1, free_field_2, free_field_3, free_field_4, free_field_5, create_date, updated_at, created_by, updated_by):
        cur = self.db.cursor()
        cur.execute(
            "INSERT INTO site (site_type, scale, special_alerts, entrepreneur, site_manager, site_office, entrance_key_required, cevilians_on_sie, personel_on_site, courses_required, ID06_required, enlistment_on_site, special_equipment_required, free_field_1, free_field_2, free_field_3, free_field_4, free_field_5, create_date, updated_at, created_by, updated_by) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (site_type, scale, special_alerts, entrepreneur, site_manager, site_office, entrance_key_required, cevilians_on_sie, personel_on_site, courses_required, ID06_required, enlistment_on_site, special_equipment_required, free_field_1, free_field_2, free_field_3, free_field_4, free_field_5, create_date, updated_at, created_by, updated_by)
        )
        self.db.commit()
        return cur.lastrowid

    def update(self, site_id, site_type, scale, special_alerts, entrepreneur, site_manager, site_office, entrance_key_required, cevilians_on_sie, personel_on_site, courses_required, ID06_required, enlistment_on_site, special_equipment_required, free_field_1, free_field_2, free_field_3, free_field_4, free_field_5, create_date, updated_at, created_by, updated_by):
        self.db.execute(
            "UPDATE site SET site_type=?, scale=?, special_alerts=?, entrepreneur=?, site_manager=?, site_office=?, entrance_key_required=?, cevilians_on_sie=?, personel_on_site=?, courses_required=?, ID06_required=?, enlistment_on_site=?, special_equipment_required=?, free_field_1=?, free_field_2=?, free_field_3=?, free_field_4=?, free_field_5=?, create_date=?, updated_at=?, created_by=?, updated_by=? WHERE site_id=?",
            (site_type, scale, special_alerts, entrepreneur, site_manager, site_office, entrance_key_required, cevilians_on_sie, personel_on_site, courses_required, ID06_required, enlistment_on_site, special_equipment_required, free_field_1, free_field_2, free_field_3, free_field_4, free_field_5, create_date, updated_at, created_by, updated_by, site_id)
        )
        self.db.commit()

    def delete(self, site_id):
        self.db.execute(
            "DELETE FROM site WHERE site_id=?",
            (site_id,)
        )
        self.db.commit()

class SiteTypesDAO:
    def __init__(self, db):
        self.db = db

    def get(self, type_id):
        return self.db.execute(
            "SELECT * FROM site_types WHERE type_id=?", (type_id,)
        ).fetchone()

    def all(self):
        return self.db.execute(
            "SELECT * FROM site_types"
        ).fetchall()

    def create(self, type_name):
        cur = self.db.cursor()
        cur.execute(
            "INSERT INTO site_types (type_name) VALUES (?)",
            (type_name,)
        )
        self.db.commit()
        return cur.lastrowid

    def update(self, type_id, type_name):
        self.db.execute(
            "UPDATE site_types SET type_name=? WHERE type_id=?",
            (type_name, type_id)
        )
        self.db.commit()

    def delete(self, type_id):
        self.db.execute(
            "DELETE FROM site_types WHERE type_id=?",
            (type_id,)
        )
        self.db.commit()

class TeamDAO:
    def __init__(self, db):
        self.db = db

    def get(self, team_id):
        return self.db.execute(
            "SELECT * FROM team WHERE team_id=?", (team_id,)
        ).fetchone()

    def all(self):
        return self.db.execute(
            "SELECT * FROM team"
        ).fetchall()

    def create(self, team_name, created_date, description, area_id):
        cur = self.db.cursor()
        cur.execute(
            "INSERT INTO team (team_name, created_date, description, area_id) VALUES (?, ?, ?, ?)",
            (team_name, created_date, description, area_id)
        )
        self.db.commit()
        return cur.lastrowid

    def update(self, team_id, team_name, created_date, description, area_id):
        self.db.execute(
            "UPDATE team SET team_name=?, created_date=?, description=?, area_id=? WHERE team_id=?",
            (team_name, created_date, description, area_id, team_id)
        )
        self.db.commit()

    def delete(self, team_id):
        self.db.execute(
            "DELETE FROM team WHERE team_id=?",
            (team_id,)
        )
        self.db.commit()

class UserDAO:
    def __init__(self, db):
        self.db = db

    def get(self, user_id):
        return self.db.execute(
            "SELECT * FROM user WHERE user_id=?", (user_id,)
        ).fetchone()

    def all(self):
        return self.db.execute(
            "SELECT * FROM user"
        ).fetchall()

    def create(self, username, password, email_address, created_at, team_id, is_auth, auth_date, auth_token_id):
        cur = self.db.cursor()
        cur.execute(
            "INSERT INTO user (username, password, email_address, created_at, team_id, is_auth, auth_date, auth_token_id) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (username, password, email_address, created_at, team_id, is_auth, auth_date, auth_token_id)
        )
        self.db.commit()
        return cur.lastrowid

    def update(self, user_id, username, password, email_address, created_at, team_id, is_auth, auth_date, auth_token_id):
        self.db.execute(
            "UPDATE user SET username=?, password=?, email_address=?, created_at=?, team_id=?, is_auth=?, auth_date=?, auth_token_id=? WHERE user_id=?",
            (username, password, email_address, created_at, team_id, is_auth, auth_date, auth_token_id, user_id)
        )
        self.db.commit()

    def delete(self, user_id):
        self.db.execute(
            "DELETE FROM user WHERE user_id=?",
            (user_id,)
        )
        self.db.commit()

class UserRoleMapDAO:
    def __init__(self, db):
        self.db = db

    def get(self, urm_id):
        return self.db.execute(
            "SELECT * FROM user_role_map WHERE urm_id=?", (urm_id,)
        ).fetchone()

    def all(self):
        return self.db.execute(
            "SELECT * FROM user_role_map"
        ).fetchall()

    def create(self, user_id, role_id):
        cur = self.db.cursor()
        cur.execute(
            "INSERT INTO user_role_map (user_id, role_id) VALUES (?, ?)",
            (user_id, role_id)
        )
        self.db.commit()
        return cur.lastrowid

    def update(self, urm_id, user_id, role_id):
        self.db.execute(
            "UPDATE user_role_map SET user_id=?, role_id=? WHERE urm_id=?",
            (user_id, role_id, urm_id)
        )
        self.db.commit()

    def delete(self, urm_id):
        self.db.execute(
            "DELETE FROM user_role_map WHERE urm_id=?",
            (urm_id,)
        )
        self.db.commit()

# Services (manual wiring example)

class AreaService:
    def __init__(self, db):
        self.dao = AreaDAO(db)

class AreaTypesService:
    def __init__(self, db):
        self.dao = AreaTypesDAO(db)

class AuthTokensService:
    def __init__(self, db):
        self.dao = AuthTokensDAO(db)

class BudgetService:
    def __init__(self, db):
        self.dao = BudgetDAO(db)

class BudgetArchiveService:
    def __init__(self, db):
        self.dao = BudgetArchiveDAO(db)

class BudgetItemService:
    def __init__(self, db):
        self.dao = BudgetItemDAO(db)

class CacheService:
    def __init__(self, db):
        self.dao = CacheDAO(db)

class CalendarService:
    def __init__(self, db):
        self.dao = CalendarDAO(db)

class CalendarTypesService:
    def __init__(self, db):
        self.dao = CalendarTypesDAO(db)

class ColorService:
    def __init__(self, db):
        self.dao = ColorDAO(db)

class CostEstimateService:
    def __init__(self, db):
        self.dao = CostEstimateDAO(db)

class CostEstimateItemService:
    def __init__(self, db):
        self.dao = CostEstimateItemDAO(db)

class CustomerBusinessesService:
    def __init__(self, db):
        self.dao = CustomerBusinessesDAO(db)

class CustomerTypesService:
    def __init__(self, db):
        self.dao = CustomerTypesDAO(db)

class CustomersService:
    def __init__(self, db):
        self.dao = CustomersDAO(db)

class IssueItemService:
    def __init__(self, db):
        self.dao = IssueItemDAO(db)

class IssuesService:
    def __init__(self, db):
        self.dao = IssuesDAO(db)

class PermissionService:
    def __init__(self, db):
        self.dao = PermissionDAO(db)

class PermissionGroupService:
    def __init__(self, db):
        self.dao = PermissionGroupDAO(db)

class PriorityListService:
    def __init__(self, db):
        self.dao = PriorityListDAO(db)

class ProjectService:
    def __init__(self, db):
        self.dao = ProjectDAO(db)

class ProjectArchiveService:
    def __init__(self, db):
        self.dao = ProjectArchiveDAO(db)

class ProjectStatusService:
    def __init__(self, db):
        self.dao = ProjectStatusDAO(db)

class ProjectTypeService:
    def __init__(self, db):
        self.dao = ProjectTypeDAO(db)

class RoleService:
    def __init__(self, db):
        self.dao = RoleDAO(db)

class RolePermissionMapService:
    def __init__(self, db):
        self.dao = RolePermissionMapDAO(db)

class RolePermissionsService:
    def __init__(self, db):
        self.dao = RolePermissionsDAO(db)

class SchematicsService:
    def __init__(self, db):
        self.dao = SchematicsDAO(db)

class SiteService:
    def __init__(self, db):
        self.dao = SiteDAO(db)

class SiteTypesService:
    def __init__(self, db):
        self.dao = SiteTypesDAO(db)

class TeamService:
    def __init__(self, db):
        self.dao = TeamDAO(db)

class UserService:
    def __init__(self, db):
        self.dao = UserDAO(db)

class UserRoleMapService:
    def __init__(self, db):
        self.dao = UserRoleMapDAO(db)
