import sqlite3

from services.employee_service import EmployeeService


def setup_db():
    db = sqlite3.connect(":memory:")
    db.row_factory = sqlite3.Row
    db.executescript(
        """
        CREATE TABLE hr_employee (
            employee_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            first_name TEXT NOT NULL,
            last_name TEXT NOT NULL,
            email TEXT,
            phone TEXT,
            department TEXT,
            title TEXT,
            status TEXT,
            hire_date TEXT,
            manager_id INTEGER,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        );
        CREATE TABLE hr_audit_log (audit_id INTEGER PRIMARY KEY AUTOINCREMENT, actor_user_id INTEGER, entity_type TEXT, entity_id INTEGER, action TEXT, payload_json TEXT, created_at TEXT);
        """
    )
    return db


def test_create_employee():
    db = setup_db()
    service = EmployeeService(db, actor_user_id=1)
    created = service.create({
        "first_name": "Anna",
        "last_name": "Svensson",
        "email": "anna@example.com",
    })
    assert created["first_name"] == "Anna"
    assert created["last_name"] == "Svensson"
