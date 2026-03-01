import sqlite3

from services.rbac_service import RbacService


def setup_db():
    db = sqlite3.connect(":memory:")
    db.row_factory = sqlite3.Row
    db.executescript(
        """
        CREATE TABLE role (role_id INTEGER PRIMARY KEY AUTOINCREMENT, role_name TEXT, role_description TEXT);
        CREATE TABLE permission_group (group_id INTEGER PRIMARY KEY AUTOINCREMENT, group_name TEXT, group_description TEXT);
        CREATE TABLE permission (permission_id INTEGER PRIMARY KEY AUTOINCREMENT, permission_name TEXT, permission_description TEXT, group_id INTEGER);
        CREATE TABLE role_permission_map (rpm_id INTEGER PRIMARY KEY AUTOINCREMENT, role_id INTEGER, permission_id INTEGER);
        CREATE TABLE user_role_map (urm_id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, role_id INTEGER);
        CREATE TABLE hr_audit_log (audit_id INTEGER PRIMARY KEY AUTOINCREMENT, actor_user_id INTEGER, entity_type TEXT, entity_id INTEGER, action TEXT, payload_json TEXT, created_at TEXT);
        """
    )
    return db


def test_create_role_and_permission():
    db = setup_db()
    service = RbacService(db, actor_user_id=1)
    role = service.create_role("HR_MANAGER", "HR role")
    assert role["role_name"] == "HR_MANAGER"

    group_id = service.create_permission_group("HR", "HR perms")
    perm_id = service.create_permission("HR_EMPLOYEE_EDIT", "Edit employees", group_id)
    service.replace_role_permissions(role["role_id"], [perm_id])
    mappings = service.list_role_permissions()
    assert any(m["role_id"] == role["role_id"] for m in mappings)
