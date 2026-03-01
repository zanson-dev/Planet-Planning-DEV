import sqlite3
from datetime import datetime, timedelta
from app.config import DB_FILE


def now():
    return datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")


def seed_roles(cur):
    roles = [
        ("ADMIN", "Systemadministratör"),
        ("HR_MANAGER", "HR-ansvarig"),
        ("TEAM_LEAD", "Team lead"),
        ("EMPLOYEE", "Medarbetare"),
    ]
    for name, desc in roles:
        cur.execute("INSERT OR IGNORE INTO role (role_name, role_description) VALUES (?, ?)", (name, desc))


def seed_permissions(cur):
    cur.execute("INSERT OR IGNORE INTO permission_group (group_name, group_description) VALUES (?, ?)", ("HR", "HR permissions"))
    group_id = cur.execute("SELECT group_id FROM permission_group WHERE group_name=?", ("HR",)).fetchone()[0]
    perms = [
        ("HR_EMPLOYEE_EDIT", "Edit employees", group_id),
        ("HR_LEAVE_APPROVE", "Approve leave", group_id),
        ("HR_TIME_EDIT", "Edit time entries", group_id),
        ("HR_DOCUMENT_MANAGE", "Manage documents", group_id),
    ]
    for name, desc, gid in perms:
        cur.execute(
            "INSERT OR IGNORE INTO permission (permission_name, permission_description, group_id) VALUES (?, ?, ?)",
            (name, desc, gid),
        )


def seed_employees(cur):
    employees = [
        ("Anna", "Svensson", "anna@local", "HR", "HR Manager"),
        ("Oskar", "Lund", "oskar@local", "Bygg", "Team Lead"),
        ("Maja", "Lind", "maja@local", "Bygg", "Snickare"),
        ("Liam", "Berg", "liam@local", "Ekonomi", "Controller"),
        ("Elin", "Hag", "elin@local", "Projekt", "Koordinator"),
    ]
    for first, last, email, dept, title in employees:
        cur.execute(
            """
            INSERT INTO hr_employee (first_name, last_name, email, department, title, status, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, 'active', ?, ?)
            """,
            (first, last, email, dept, title, now(), now()),
        )


def seed_leave(cur):
    cur.execute("SELECT employee_id FROM hr_employee LIMIT 1")
    row = cur.fetchone()
    if not row:
        return
    employee_id = row[0]
    cur.execute(
        """
        INSERT INTO hr_leave_request (employee_id, start_date, end_date, leave_type, status, reason, created_at, updated_at)
        VALUES (?, ?, ?, 'semester', 'pending', 'Planerad semester', ?, ?)
        """,
        (employee_id, "2026-01-10", "2026-01-15", now(), now()),
    )


def seed_cases(cur):
    cur.execute("SELECT employee_id FROM hr_employee LIMIT 1")
    row = cur.fetchone()
    if not row:
        return
    employee_id = row[0]
    cur.execute(
        """
        INSERT INTO hr_case (employee_id, title, status, priority, description, created_at, updated_at)
        VALUES (?, 'Arbetsmiljo', 'open', 'medium', 'Uppfoljning av arbetsmiljo', ?, ?)
        """,
        (employee_id, now(), now()),
    )


def seed_onboarding(cur):
    cur.execute(
        "INSERT INTO hr_onboarding_template (name, description, created_at, updated_at) VALUES (?, ?, ?, ?)",
        ("Demo onboarding", "Grundlaggande onboarding", now(), now()),
    )


def main():
    with sqlite3.connect(DB_FILE) as conn:
        cur = conn.cursor()
        seed_roles(cur)
        seed_permissions(cur)
        seed_employees(cur)
        seed_leave(cur)
        seed_cases(cur)
        seed_onboarding(cur)
        conn.commit()


if __name__ == "__main__":
    main()
