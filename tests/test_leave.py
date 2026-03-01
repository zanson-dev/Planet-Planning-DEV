import sqlite3

from services.leave_service import LeaveService


def setup_db():
    db = sqlite3.connect(":memory:")
    db.row_factory = sqlite3.Row
    db.executescript(
        """
        CREATE TABLE hr_leave_request (
            leave_id INTEGER PRIMARY KEY AUTOINCREMENT,
            employee_id INTEGER NOT NULL,
            start_date TEXT NOT NULL,
            end_date TEXT NOT NULL,
            leave_type TEXT NOT NULL,
            status TEXT NOT NULL,
            reason TEXT,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        );
        CREATE TABLE hr_audit_log (audit_id INTEGER PRIMARY KEY AUTOINCREMENT, actor_user_id INTEGER, entity_type TEXT, entity_id INTEGER, action TEXT, payload_json TEXT, created_at TEXT);
        """
    )
    return db


def test_create_leave():
    db = setup_db()
    service = LeaveService(db, actor_user_id=1)
    created = service.create({
        "employee_id": 1,
        "start_date": "2026-01-01",
        "end_date": "2026-01-02",
        "leave_type": "semester",
        "status": "pending",
    })
    assert created["leave_type"] == "semester"
