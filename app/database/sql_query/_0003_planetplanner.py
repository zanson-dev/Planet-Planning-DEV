from pathlib import Path
import sqlite3

# Database path relative to this file so the script can be run directly.
BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "planet_planner.sqlite"

PERMISSION_SEED_SQL = """
    INSERT OR IGNORE INTO permission_group (group_name, group_description) VALUES
        ('PROJECT', 'Project-related permissions'),
        ('CUSTOMER', 'Customer data permissions'),
        ('FINANCE', 'Cost estimate & budget permissions'),
        ('SETTINGS', 'System configuration permissions');

    INSERT OR IGNORE INTO permission (permission_name, permission_description, group_id) VALUES
        ('PROJECT_VIEW', 'View project details', 1),
        ('PROJECT_CREATE', 'Create new projects', 1),
        ('PROJECT_EDIT', 'Edit existing projects', 1),
        ('PROJECT_DELETE', 'Delete projects', 1),
        ('PROJECT_ASSIGN', 'Assign users to projects', 1),

        ('CUSTOMER_VIEW', 'View customers', 2),
        ('CUSTOMER_EDIT', 'Edit customer data', 2),
        ('CUSTOMER_CREATE', 'Create new customers', 2),

        ('FINANCE_VIEW', 'View budgets and cost estimates', 3),
        ('FINANCE_EDIT', 'Edit financials', 3),
        ('FINANCE_APPROVE', 'Approve budgets', 3),

        ('SETTINGS_VIEW', 'View settings', 4),
        ('SETTINGS_EDIT', 'Edit system settings', 4);

    INSERT OR IGNORE INTO role (role_name, role_description) VALUES
        ('Admin', 'Full system access'),
        ('Manager', 'Manage projects, users and finance'),
        ('Worker', 'Basic system access'),
        ('Viewer', 'Read-only user');

    -- ADMIN gets all permissions
    INSERT OR IGNORE INTO role_permission_map (role_id, permission_id)
    SELECT 1, permission_id FROM permission;

    -- MANAGER
    INSERT OR IGNORE INTO role_permission_map (role_id, permission_id)
    SELECT 2, permission_id FROM permission
    WHERE permission_name IN (
        'PROJECT_VIEW', 'PROJECT_EDIT', 'PROJECT_CREATE',
        'CUSTOMER_VIEW', 'CUSTOMER_EDIT', 'FINANCE_VIEW'
    );

    -- WORKER
    INSERT OR IGNORE INTO role_permission_map (role_id, permission_id)
    SELECT 3, permission_id FROM permission
    WHERE permission_name IN (
        'PROJECT_VIEW', 'CUSTOMER_VIEW'
    );

    -- VIEWER
    INSERT OR IGNORE INTO role_permission_map (role_id, permission_id)
    SELECT 4, permission_id FROM permission
    WHERE permission_name IN ('PROJECT_VIEW');
"""

REFERENCE_SEED_SQL = """
    INSERT OR IGNORE INTO project_status (status_name, status_priority) VALUES
        ('Not started', 1),
        ('In progress', 2),
        ('Completed', 3),
        ('Blocked', 4);

    INSERT OR IGNORE INTO priority_list (priority_name) VALUES
        ('Low'),
        ('Medium'),
        ('High'),
        ('Critical');

    INSERT OR IGNORE INTO color (name, hex_value, category) VALUES
        ('Dark Background', '#0F1624', 'theme-dark'),
        ('Dark Card', '#171F2F', 'theme-dark'),
        ('Dark Border', '#2A3650', 'theme-dark'),
        ('Dark Accent Blue', '#4FC3F7', 'theme-dark'),
        ('Dark Accent Teal', '#26A69A', 'theme-dark'),
        ('Light Background', '#F5F7FA', 'theme-light'),
        ('Light Card', '#FFFFFF', 'theme-light'),
        ('Soft Border', '#D1D9E6', 'theme-light'),
        ('Primary Blue', '#2196F3', 'theme-light'),
        ('Primary Green', '#4CAF50', 'theme-light'),
        ('Status Not Started', '#B0BEC5', 'status'),
        ('Status In Progress', '#42A5F5', 'status'),
        ('Status Completed', '#66BB6A', 'status'),
        ('Status Blocked', '#EF5350', 'status'),
        ('Priority Low', '#81C784', 'priority'),
        ('Priority Medium', '#FFEE58', 'priority'),
        ('Priority High', '#FF7043', 'priority'),
        ('Priority Critical', '#D32F2F', 'priority'),
        ('Graph Blue Light', '#4FC3F7', 'graph'),
        ('Graph Blue Dark', '#0288D1', 'graph'),
        ('Graph Orange Light', '#FFB74D', 'graph'),
        ('Graph Orange Dark', '#F57C00', 'graph'),
        ('Graph Green Light', '#81C784', 'graph'),
        ('Graph Green Dark', '#388E3C', 'graph');

    INSERT OR IGNORE INTO project_type (type_name, type_description) VALUES
        ('Construction', 'Construction project'),
        ('Service', 'Service project'),
        ('ROT', 'ROT project');

    INSERT OR IGNORE INTO area_types (area_type)use
    VALUES ('city'), ('township'), ('county'), ('landscape');
"""


def print_to_sql():
    """
    Generate a standalone SQL script that contains the schema plus seed data.
    The script is written next to this module for easy inspection or import.
    """
    schema_sql = sqlQuery().strip()
    seed_sections = [
        PERMISSION_SEED_SQL.strip(),
        REFERENCE_SEED_SQL.strip(),
    ]
    seed_sql = "\n\n".join(section for section in seed_sections if section)
    full_sql = f"{schema_sql}\n\n{seed_sql}\n"

    output_file = BASE_DIR / "planetplanner_full.sql"
    output_file.write_text(full_sql, encoding="utf-8")
    print(f"SQL script written to {output_file}")
    return output_file


def init_db(query: str, db_path: Path = DB_PATH):
    """Create database schema from the provided SQL script."""
    with sqlite3.connect(db_path) as conn:
        conn.executescript(query)
        conn.commit()


def seed_data(db_path: Path = DB_PATH):
    """Seed tables with initial reference data."""
    with sqlite3.connect(db_path) as conn:
        cur = conn.cursor()

        cur.executescript(PERMISSION_SEED_SQL)
        cur.executescript(REFERENCE_SEED_SQL)

        conn.commit()


def sqlQuery() -> str:
    """Return the SQL needed to create the database schema."""
    return """
        PRAGMA foreign_keys = ON;

        CREATE TABLE IF NOT EXISTS calendar_types (
            type_id INTEGER PRIMARY KEY AUTOINCREMENT,
            type_name TEXT NOT NULL,
            type_description TEXT
        );

        CREATE TABLE IF NOT EXISTS area_types (
            area_type_id INTEGER PRIMARY KEY AUTOINCREMENT,
            area_type TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS area (
            area_id INTEGER PRIMARY KEY AUTOINCREMENT,
            area_name TEXT NOT NULL,
            area_type_id INTEGER,
            region TEXT,
            country TEXT DEFAULT 'Sweden',
            postal_code TEXT,
            latitude REAL,
            longitude REAL,
            FOREIGN KEY(area_type_id) REFERENCES area_types(area_type_id)
        );

        CREATE TABLE IF NOT EXISTS team (
            team_id INTEGER PRIMARY KEY AUTOINCREMENT,
            team_name TEXT NOT NULL UNIQUE,
            created_date DATETIME DEFAULT CURRENT_TIMESTAMP,
            description TEXT,
            area_id INTEGER,
            FOREIGN KEY(area_id) REFERENCES area(area_id)
        );

        CREATE TABLE IF NOT EXISTS user (
            user_id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL,
            email_address TEXT NOT NULL UNIQUE,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            team_id INTEGER,
            is_auth INTEGER,
            auth_date DATETIME,
            auth_token_id TEXT,
            FOREIGN KEY(team_id) REFERENCES team(team_id)
        );

        CREATE TABLE IF NOT EXISTS permission_group (
            group_id INTEGER PRIMARY KEY AUTOINCREMENT,
            group_name TEXT NOT NULL UNIQUE,
            group_description TEXT
        );

        CREATE TABLE IF NOT EXISTS permission (
            permission_id INTEGER PRIMARY KEY AUTOINCREMENT,
            permission_name TEXT NOT NULL UNIQUE,
            permission_description TEXT,
            group_id INTEGER,
            FOREIGN KEY(group_id) REFERENCES permission_group(group_id)
        );

        CREATE TABLE IF NOT EXISTS role (
            role_id INTEGER PRIMARY KEY AUTOINCREMENT,
            role_name TEXT NOT NULL UNIQUE,
            role_description TEXT
        );

        CREATE TABLE IF NOT EXISTS role_permission_map (
            rpm_id INTEGER PRIMARY KEY AUTOINCREMENT,
            role_id INTEGER NOT NULL,
            permission_id INTEGER NOT NULL,
            FOREIGN KEY(role_id) REFERENCES role(role_id),
            FOREIGN KEY(permission_id) REFERENCES permission(permission_id),
            UNIQUE(role_id, permission_id)
        );

        CREATE TABLE IF NOT EXISTS user_role_map (
            urm_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            role_id INTEGER NOT NULL,
            FOREIGN KEY(user_id) REFERENCES user(user_id),
            FOREIGN KEY(role_id) REFERENCES role(role_id),
            UNIQUE(user_id, role_id)
        );

        CREATE TABLE IF NOT EXISTS calendar (
            calendar_id INTEGER PRIMARY KEY AUTOINCREMENT,
            create_date DATETIME DEFAULT CURRENT_TIMESTAMP,
            update_date DATETIME,
            calendar_date DATETIME,
            type_id INTEGER,
            updated_by INTEGER,
            created_by INTEGER,
            FOREIGN KEY(type_id) REFERENCES calendar_types(type_id),
            FOREIGN KEY(updated_by) REFERENCES user(user_id),
            FOREIGN KEY(created_by) REFERENCES user(user_id)
        );

        CREATE TABLE IF NOT EXISTS color (
            color_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            hex_value TEXT NOT NULL,
            category TEXT
        );

        CREATE TABLE IF NOT EXISTS project_archive (
            archive_id INTEGER PRIMARY KEY AUTOINCREMENT,
            archived TEXT,
            archive_date DATETIME DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS project_status (
            status_id INTEGER PRIMARY KEY AUTOINCREMENT,
            status_name TEXT NOT NULL UNIQUE,
            status_priority INTEGER
        );

        CREATE TABLE IF NOT EXISTS issues (
            issue_id INTEGER PRIMARY KEY AUTOINCREMENT,
            issue_title TEXT NOT NULL,
            issue_description TEXT NOT NULL,
            issue_date DATETIME NOT NULL,
            issue_owner INTEGER NOT NULL,
            issue_status INTEGER,
            issue_calendar INTEGER,
            FOREIGN KEY(issue_calendar) REFERENCES calendar(calendar_id),
            FOREIGN KEY(issue_owner) REFERENCES user(user_id),
            FOREIGN KEY(issue_status) REFERENCES project_status(status_id)
        );

        CREATE TABLE IF NOT EXISTS issue_item (
            issue_item_id INTEGER PRIMARY KEY AUTOINCREMENT,
            issue_id INTEGER NOT NULL,
            item_title TEXT NOT NULL,
            item_description TEXT,
            category TEXT,
            item_status INTEGER,
            assigned_to INTEGER,
            assigned_date DATETIME,
            completed_date DATETIME,
            priority INTEGER,
            estimated_hours REAL,
            actual_hours REAL,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            updated_at DATETIME,
            created_by INTEGER,
            updated_by INTEGER,
            FOREIGN KEY(issue_id) REFERENCES issues(issue_id),
            FOREIGN KEY(item_status) REFERENCES project_status(status_id),
            FOREIGN KEY(assigned_to) REFERENCES user(user_id),
            FOREIGN KEY(created_by) REFERENCES user(user_id),
            FOREIGN KEY(updated_by) REFERENCES user(user_id)
        );

        CREATE TABLE IF NOT EXISTS project_type (
            type_id INTEGER PRIMARY KEY AUTOINCREMENT,
            type_name TEXT NOT NULL UNIQUE,
            type_description TEXT
        );

        CREATE TABLE IF NOT EXISTS customer_types (
            type_id INTEGER PRIMARY KEY AUTOINCREMENT,
            type_name TEXT NOT NULL UNIQUE
        );

        CREATE TABLE IF NOT EXISTS site_types (
            type_id INTEGER PRIMARY KEY AUTOINCREMENT,
            type_name TEXT NOT NULL UNIQUE
        );

        CREATE TABLE IF NOT EXISTS customer_businesses (
            business_id INTEGER PRIMARY KEY AUTOINCREMENT,
            business_name TEXT NOT NULL UNIQUE,
            business_status TEXT,
            area_id INTEGER,
            site_id INTEGER,
            create_date DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(area_id) REFERENCES area(area_id),
            FOREIGN KEY(site_id) REFERENCES site(site_id)
        );

        CREATE TABLE IF NOT EXISTS site (
            site_id INTEGER PRIMARY KEY AUTOINCREMENT,
            site_type INTEGER,
            scale TEXT,
            special_alerts TEXT,
            entrepreneur INTEGER,
            site_manager TEXT,
            site_office TEXT,
            entrance_key_required TEXT,
            cevilians_on_sie TEXT,
            personel_on_site TEXT,
            courses_required TEXT,
            ID06_required TEXT,
            enlistment_on_site TEXT,
            special_equipment_required TEXT,
            free_field_1 TEXT,
            free_field_2 TEXT,
            free_field_3 TEXT,
            free_field_4 TEXT,
            free_field_5 TEXT,
            create_date DATETIME DEFAULT CURRENT_TIMESTAMP,
            updated_at DATETIME,
            created_by INTEGER,
            updated_by INTEGER,
            FOREIGN KEY(entrepreneur) REFERENCES customer_businesses(business_id),
            FOREIGN KEY(created_by) REFERENCES user(user_id),
            FOREIGN KEY(updated_by) REFERENCES user(user_id),
            FOREIGN KEY(site_type) REFERENCES site_types(type_id)
        );

        CREATE TABLE IF NOT EXISTS customers (
            customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
            fullname TEXT NOT NULL,
            email_address TEXT NOT NULL,
            phone_number TEXT,
            status TEXT,
            main_contact_id INTEGER,
            business_id INTEGER,
            customer_type_id INTEGER,
            create_date DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(main_contact_id) REFERENCES user(user_id),
            FOREIGN KEY(business_id) REFERENCES customer_businesses(business_id),
            FOREIGN KEY(customer_type_id) REFERENCES customer_types(type_id)
        );

        CREATE TABLE IF NOT EXISTS schematics (
            schematics_id INTEGER PRIMARY KEY AUTOINCREMENT,
            schematics_path TEXT,
            schematics_notes TEXT,
            schematics_create_date DATETIME DEFAULT CURRENT_TIMESTAMP,
            schematics_update_date DATETIME,
            schematics_uploaded_by INTEGER,
            schematics_modified_by INTEGER,
            schematics_owner INTEGER,
            schematics_customer INTEGER,
            schematics_validated INTEGER,
            schematics_validated_by INTEGER,
            schematics_validated_date DATETIME,
            FOREIGN KEY(schematics_customer) REFERENCES customer_businesses(business_id),
            FOREIGN KEY(schematics_uploaded_by) REFERENCES user(user_id),
            FOREIGN KEY(schematics_modified_by) REFERENCES user(user_id),
            FOREIGN KEY(schematics_owner) REFERENCES user(user_id),
            FOREIGN KEY(schematics_validated_by) REFERENCES user(user_id)
        );

        CREATE TABLE IF NOT EXISTS cost_estimate (
            cost_estimate_id INTEGER PRIMARY KEY AUTOINCREMENT,
            total_amount REAL,
            currency TEXT DEFAULT 'SEK',
            net_amount REAL,
            operating_cost REAL,
            admin_cost REAL,
            business_expenses REAL,
            overhead_percent REAL,
            overhead_amount REAL,
            markup_percent REAL,
            markup_amount REAL,
            notes TEXT,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            updated_at DATETIME,
            created_by INTEGER,
            updated_by INTEGER,
            FOREIGN KEY (created_by) REFERENCES user(user_id),
            FOREIGN KEY (updated_by) REFERENCES user(user_id)
        );

        CREATE TABLE IF NOT EXISTS cost_estimate_item (
            cost_estimate_item_id INTEGER PRIMARY KEY AUTOINCREMENT,
            cost_estimate_id INTEGER NOT NULL,
            item_name TEXT NOT NULL,
            item_description TEXT,
            item_category TEXT,
            unit TEXT,
            quantity REAL,
            unit_cost REAL,
            line_total REAL,
            FOREIGN KEY (cost_estimate_id) REFERENCES cost_estimate(cost_estimate_id)
        );

        CREATE TABLE IF NOT EXISTS budget (
            budget_id INTEGER PRIMARY KEY AUTOINCREMENT,
            total_amount REAL,
            currency TEXT DEFAULT 'SEK',
            expected_revenue REAL,
            expected_profit REAL,
            fixed_costs REAL,
            variable_costs REAL,
            notes TEXT,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            updated_at DATETIME,
            created_by INTEGER,
            updated_by INTEGER,
            FOREIGN KEY (created_by) REFERENCES user(user_id),
            FOREIGN KEY (updated_by) REFERENCES user(user_id)
        );

        CREATE TABLE IF NOT EXISTS budget_item (
            budget_item_id INTEGER PRIMARY KEY AUTOINCREMENT,
            budget_id INTEGER NOT NULL,
            item_name TEXT NOT NULL,
            category TEXT,
            description TEXT,
            unit TEXT,
            quantity REAL,
            unit_cost REAL,
            line_total REAL,
            FOREIGN KEY (budget_id) REFERENCES budget(budget_id)
        );

        CREATE TABLE IF NOT EXISTS budget_archive (
            budget_archive_id INTEGER PRIMARY KEY AUTOINCREMENT,
            source_budget_id  INTEGER,
            name              TEXT,
            description       TEXT,
            version           INTEGER,
            total_amount      REAL,
            currency          TEXT,
            expected_revenue  REAL,
            expected_profit   REAL,
            fixed_costs       REAL,
            variable_costs    REAL,
            notes             TEXT,
            archived_at       DATETIME DEFAULT CURRENT_TIMESTAMP,
            archived_by       INTEGER,
            FOREIGN KEY (source_budget_id) REFERENCES budget(budget_id),
            FOREIGN KEY (archived_by) REFERENCES user(user_id)
        );

        CREATE TABLE IF NOT EXISTS priority_list (
            priority_id INTEGER PRIMARY KEY AUTOINCREMENT,
            priority_name TEXT NOT NULL UNIQUE
        );

        CREATE TABLE IF NOT EXISTS project (
            project_id INTEGER PRIMARY KEY AUTOINCREMENT,
            project TEXT NOT NULL,
            description TEXT,
            create_date DATETIME DEFAULT CURRENT_TIMESTAMP,
            update_date DATETIME,
            updated_by TEXT,
            calendar_id INTEGER,
            color_id INTEGER,
            user_id INTEGER,
            archive_id INTEGER,
            team_id INTEGER,
            current_status_id INTEGER,
            issue_id INTEGER,
            user_role_id INTEGER,
            type_id INTEGER,
            location_id INTEGER,
            schematics_id INTEGER,
            cost_estimate_id INTEGER,
            budget_id INTEGER,
            diviation_exist INTEGER DEFAULT 0,
            priority_id INTEGER,
            FOREIGN KEY(calendar_id) REFERENCES calendar(calendar_id),
            FOREIGN KEY(color_id) REFERENCES color(color_id),
            FOREIGN KEY(user_id) REFERENCES user(user_id),
            FOREIGN KEY(archive_id) REFERENCES project_archive(archive_id),
            FOREIGN KEY(team_id) REFERENCES team(team_id),
            FOREIGN KEY(current_status_id) REFERENCES project_status(status_id),
            FOREIGN KEY(issue_id) REFERENCES issues(issue_id),
            FOREIGN KEY(user_role_id) REFERENCES role(role_id),
            FOREIGN KEY(type_id) REFERENCES project_type(type_id),
            FOREIGN KEY(location_id) REFERENCES area(area_id),
            FOREIGN KEY(schematics_id) REFERENCES schematics(schematics_id),
            FOREIGN KEY(cost_estimate_id) REFERENCES cost_estimate(cost_estimate_id),
            FOREIGN KEY(budget_id) REFERENCES budget(budget_id),
            FOREIGN KEY(priority_id) REFERENCES priority_list(priority_id)
        );
    """


if __name__ == "__main__":
    schema = sqlQuery()
    init_db(schema)
    seed_data()
    print("Database created and seeded successfully!")
