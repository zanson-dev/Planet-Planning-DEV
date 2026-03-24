#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sqlite3
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

import bcrypt

REPO_ROOT = Path(__file__).resolve().parents[1]
APP_DIR = REPO_ROOT / "app"
<<<<<<< Updated upstream
MIGRATIONS_DIR = APP_DIR / "database" / "migrations"
=======
>>>>>>> Stashed changes
repo_root_str = str(REPO_ROOT)
app_dir_str = str(APP_DIR)
for path in (repo_root_str, app_dir_str):
    if path in sys.path:
        sys.path.remove(path)
sys.path.insert(0, repo_root_str)
sys.path.insert(1, app_dir_str)

from app.config import DB_FILE
<<<<<<< Updated upstream
from app.database.sql_query._0003_planetplanner import sqlQuery
from scripts.seed_budget_and_cost_categories import upsert_budget_categories, upsert_cost_categories
=======
>>>>>>> Stashed changes


DEMO_USERNAME = "demo_admin"
DEMO_EMAIL = "demo.admin@kalkyl.local"
DEMO_PASSWORD = "password123"
DEMO_ROLE = "ADMIN"
DEMO_COMPANIES = [
    {
        "company_name": "DEMO Bygg Nord AB",
        "org_number": "556100-1001",
        "email_address": "kontakt@demo-bygg-nord.se",
        "phone_number": "+46101234567",
        "address": "Demoallén 10, 111 22 Stockholm",
    },
    {
        "company_name": "DEMO Fastighet Syd AB",
        "org_number": "556100-1002",
        "email_address": "info@demo-fastighet-syd.se",
        "phone_number": "+46401234567",
        "address": "Prototypgatan 4, 211 20 Malmö",
    },
]
DEMO_CLIENTS = [
    {
        "fullname": "DEMO Klient Anna Andersson",
        "email_address": "anna.andersson.demo@kalkyl.local",
        "phone_number": "+46700000001",
        "company_name": "DEMO Bygg Nord AB",
        "contact_name": "Anna Andersson",
        "contact_email": "anna.andersson.demo@kalkyl.local",
        "contact_phone": "+46700000001",
        "notes": "Seedad demoklient for prototypfloden.",
        "address": "Demoallén 10, 111 22 Stockholm",
    },
    {
        "fullname": "DEMO Klient Erik Berg",
        "email_address": "erik.berg.demo@kalkyl.local",
        "phone_number": "+46700000002",
        "company_name": "DEMO Fastighet Syd AB",
        "contact_name": "Erik Berg",
        "contact_email": "erik.berg.demo@kalkyl.local",
        "contact_phone": "+46700000002",
        "notes": "Seedad demoklient for prototypfloden.",
        "address": "Prototypgatan 4, 211 20 Malmö",
    },
]
DEMO_CONTACTS = [
    {
        "full_name": "DEMO Kontakt Anna Andersson",
        "client_name": "DEMO Klient Anna Andersson",
        "company_name": "DEMO Bygg Nord AB",
        "role_title": "Platschef",
        "email": "kontakt.anna@kalkyl.local",
        "phone": "+46700010001",
        "is_primary": 1,
        "decision_level": "decision-maker",
        "notes": "Seedad primär kontakt för demoklienten.",
    },
    {
        "full_name": "DEMO Kontakt Erik Berg",
        "client_name": "DEMO Klient Erik Berg",
        "company_name": "DEMO Fastighet Syd AB",
        "role_title": "Inköpare",
        "email": "kontakt.erik@kalkyl.local",
        "phone": "+46700010002",
        "is_primary": 1,
        "decision_level": "owner",
        "notes": "Seedad beslutsfattare för demoklienten.",
    },
]
DEMO_CONTRACTS = [
    {
        "title": "DEMO Ramavtal VS installation",
        "client_name": "DEMO Klient Anna Andersson",
        "company_name": "DEMO Bygg Nord AB",
        "contract_type": "ABT06",
        "status": "active",
        "start_date": "2026-01-01",
        "end_date": "2026-12-31",
        "renewal_notice_days": 60,
        "contract_value": 1850000.0,
        "billing_model": "Fast pris",
        "payment_terms": "30 dagar netto",
        "scope_summary": "Installation och samordning för demoprojekt.",
        "risk_notes": "Indexjustering enligt avtal.",
    },
    {
        "title": "DEMO Serviceavtal Fastighet",
        "client_name": "DEMO Klient Erik Berg",
        "company_name": "DEMO Fastighet Syd AB",
        "contract_type": "Serviceavtal",
        "status": "signed",
        "start_date": "2026-02-01",
        "end_date": "2027-01-31",
        "renewal_notice_days": 90,
        "contract_value": 620000.0,
        "billing_model": "Löpande",
        "payment_terms": "20 dagar netto",
        "scope_summary": "Löpande service och tillsyn.",
        "risk_notes": "Kräver planerad bemanning i toppar.",
    },
]
DEMO_OPPORTUNITIES = [
    {
        "project_name": "DEMO Pipeline Sjukhus Etapp 2",
        "client_name": "DEMO Klient Anna Andersson",
        "company_name": "DEMO Bygg Nord AB",
        "stage": "proposal",
        "probability": 65,
        "estimated_value": 2400000.0,
        "expected_start_date": "2026-06-01",
        "decision_date": "2026-05-10",
        "priority": "high",
        "notes": "Seedad pipelinepost för klientekonomin.",
    },
    {
        "project_name": "DEMO Pipeline Driftcenter",
        "client_name": "DEMO Klient Erik Berg",
        "company_name": "DEMO Fastighet Syd AB",
        "stage": "qualified",
        "probability": 40,
        "estimated_value": 950000.0,
        "expected_start_date": "2026-08-15",
        "decision_date": "2026-07-01",
        "priority": "medium",
        "notes": "Seedad framtida affärsmöjlighet för demo.",
    },
]
DEMO_PROJECTS = [
    ("DEMO - Kontorsrenovering City", "Renovering av kontorsyta med nya rum och teknik."),
    ("DEMO - Nyproduktion Radhus", "Planering och uppfoljning av nytt radhusomrade."),
    ("DEMO - Serviceavtal Fastighet", "Lopande servicejobb med planerade atgarder."),
]
DEMO_PROJECT_ISSUE = {
    "title": "DEMO Issue Ventilation zon B",
    "description": "Injustering blockerad tills ny givare ar monterad.",
    "date": "2026-03-10",
    "status_name": "In progress",
}
DEMO_PROJECT_DEVIATION = {
    "title": "DEMO Avvikelse Extra kabeldragning",
    "description": "Extra kabeldragning kravdes efter omprojektering i zon B.",
    "impact": "Extra kostnad 18 000 SEK",
}
DEMO_PROJECT_DEVIATION_NOTE = "DEMO Notering Bestallaren godkande extra kabeldragning efter platsmote."
DEMO_PROJECT_TIME_ENTRY = {
    "entry_date": "2026-03-11",
    "hours": 3.5,
    "notes": "DEMO Tid Felsokning och extra kabeldragning i zon B.",
}
DEMO_PROJECT_DIARY_ENTRY = {
    "entry_date": "2026-03-11",
    "headline": "DEMO Dagbok Etapp 1 slutford",
    "progress_notes": "Ventilation och kabeldragning samordnades enligt reviderad plan.",
    "safety_notes": "Skyddsronde genomford och arbetsomradet avsparrat.",
    "blockers": "Vantar slutlig verifiering av givare innan full drift.",
    "crew_count": 6,
}
DEMO_GANTT_TASKS = [
    {
        "name": "DEMO Gantt Projektering klar",
        "start": "2099-03-01",
        "end": "2099-03-03",
        "progress": 100,
        "assigned_to": "demo_admin",
        "color": "#34d399",
        "notes": "Seedad klar aktivitet for tidsplansdemon.",
        "sort_order": 0,
    },
    {
        "name": "DEMO Gantt Installation paborjad",
        "start": "2099-03-04",
        "end": "2099-03-10",
        "progress": 45,
        "assigned_to": "demo_admin",
        "color": "#60a5fa",
        "notes": "Seedad pagaende aktivitet for tidsplansdemon.",
        "sort_order": 1,
    },
    {
        "name": "DEMO Gantt Slutprovning planerad",
        "start": "2099-03-11",
        "end": "2099-03-14",
        "progress": 0,
        "assigned_to": "demo_admin",
        "color": "#fbbf24",
        "notes": "Seedad framtida aktivitet for tidsplansdemon.",
        "sort_order": 2,
    },
]
DEMO_BUDGET = {
    "project_index": 1,
    "total_amount": 650000.0,
    "currency": "SEK",
    "expected_profit": 12.0,
    "notes": "DEMO Budget for budget and project economy flow.",
}
DEMO_BUDGET_ITEMS = [
    {"category_name": "Projektering", "description": "DEMO Budget Projektering", "unit_cost": 120000.0, "line_total": 120000.0},
    {"category_name": "VVS", "description": "DEMO Budget VVS", "unit_cost": 180000.0, "line_total": 180000.0},
    {"category_name": "El & Tele", "description": "DEMO Budget El & Tele", "unit_cost": 200000.0, "line_total": 200000.0},
]
DEMO_COST_ESTIMATE = {
    "project_index": 1,
    "total_amount": 650000.0,
    "currency": "SEK",
    "notes": "DEMO Cost estimate for budget and project economy flow.",
}
DEMO_COST_ESTIMATE_ITEMS = [
    {
        "cost_category_name": "Projektering - Arkitekt",
        "item_name": "DEMO CE Arkitekt",
        "item_description": "Seedad projekteringspost for ekonomidemon.",
        "unit": "tim",
        "quantity": 120.0,
        "unit_cost": 500.0,
        "line_total": 60000.0,
    },
    {
        "cost_category_name": "VVS - Ventilation",
        "item_name": "DEMO CE Ventilation",
        "item_description": "Seedad ventilationspost for ekonomidemon.",
        "unit": "st",
        "quantity": 1.0,
        "unit_cost": 140000.0,
        "line_total": 140000.0,
    },
    {
        "cost_category_name": "El - Kraft/Belysning",
        "item_name": "DEMO CE Elkraft",
        "item_description": "Seedad elkraftspost for ekonomidemon.",
        "unit": "st",
        "quantity": 1.0,
        "unit_cost": 180000.0,
        "line_total": 180000.0,
    },
]
DEMO_INCOMING_INVOICES = [
    {
        "supplier_name": "DEMO Incoming Pending Leverantor AB",
        "supplier_email": "pending.leverantor@kalkyl.local",
        "amount": 35000.0,
        "currency": "SEK",
        "due_date": "2099-04-10",
        "status": "received",
        "workflow_state": "pending",
        "current_step": 2,
        "approved": False,
        "allocation_amount": None,
    },
    {
        "supplier_name": "DEMO Incoming Approved Leverantor AB",
        "supplier_email": "approved.leverantor@kalkyl.local",
        "amount": 50000.0,
        "currency": "SEK",
        "due_date": "2099-04-20",
        "status": "approved",
        "workflow_state": "approved",
        "current_step": 3,
        "approved": True,
        "allocation_amount": 50000.0,
    },
]
DEMO_EMPLOYEES = [
    ("Demo", "Chef", "demo.chef@kalkyl.local", "Ledning", "Operations Lead"),
    ("Demo", "HR", "demo.hr@kalkyl.local", "HR", "HR Manager"),
    ("Demo", "Projekt", "demo.projekt@kalkyl.local", "Projekt", "Project Manager"),
]
DEMO_DASHBOARD_NAME = "DEMO Oversikt"
DEMO_DASHBOARD_SLUG = "demo-oversikt"
DEMO_INVOICE_NUMBER = "DEMO-INV-0001"


def now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def _is_retryable_sqlite_error(exc: sqlite3.OperationalError) -> bool:
    message = str(exc).lower()
    return any(
        marker in message
        for marker in (
            "database is locked",
            "database is busy",
            "disk i/o error",
        )
    )


def commit_with_retry(conn: sqlite3.Connection, attempts: int = 3, delay_seconds: float = 0.2) -> None:
    last_error: sqlite3.OperationalError | None = None
    for attempt in range(1, attempts + 1):
        try:
            conn.commit()
            return
        except sqlite3.OperationalError as exc:
            last_error = exc
            if not _is_retryable_sqlite_error(exc) or attempt == attempts:
                raise
            time.sleep(delay_seconds * attempt)
    if last_error is not None:
        raise last_error


<<<<<<< Updated upstream
def table_exists(conn: sqlite3.Connection, table_name: str) -> bool:
    row = conn.execute(
        "SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = ?",
        (table_name,),
    ).fetchone()
    return row is not None


def ensure_demo_schema(conn: sqlite3.Connection) -> None:
    required_tables = (
        "user",
        "role",
        "project",
        "companies",
        "clientlist",
        "client_contracts",
        "client_opportunities",
        "dashboards",
        "outgoing_invoice",
        "incoming_invoice",
    )
    if all(table_exists(conn, name) for name in required_tables):
        return

    if not table_exists(conn, "user") or not table_exists(conn, "project"):
        conn.executescript(sqlQuery())
        commit_with_retry(conn)

    if not table_exists(conn, "gantt_task"):
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS gantt_task (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                task_id INTEGER UNIQUE,
                project_id INTEGER,
                name TEXT NOT NULL,
                start TEXT,
                end TEXT,
                progress INTEGER DEFAULT 0,
                assigned_to TEXT,
                color TEXT,
                dependencies TEXT,
                notes TEXT,
                budget_category_id INTEGER,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
                sort_order INTEGER DEFAULT 0,
                is_subheader INTEGER NOT NULL DEFAULT 0,
                group_id INTEGER,
                type TEXT NOT NULL DEFAULT 'task',
                status TEXT NOT NULL DEFAULT 'not_started',
                FOREIGN KEY(project_id) REFERENCES project(project_id),
                FOREIGN KEY(group_id) REFERENCES gantt_task(id)
            );

            CREATE TRIGGER IF NOT EXISTS gantt_task_sync_task_id_insert
            AFTER INSERT ON gantt_task
            FOR EACH ROW
            WHEN NEW.task_id IS NULL
            BEGIN
                UPDATE gantt_task SET task_id = NEW.id WHERE id = NEW.id;
            END;
            """
        )
        commit_with_retry(conn)

    for migration_path in sorted(MIGRATIONS_DIR.glob("*.sql")):
        sql_script = migration_path.read_text(encoding="utf-8")
        try:
            conn.executescript(sql_script)
        except sqlite3.OperationalError as exc:
            message = str(exc).lower()
            if any(
                marker in message
                for marker in (
                    "duplicate column name",
                    "already exists",
                )
            ):
                continue
            raise
    commit_with_retry(conn)


=======
>>>>>>> Stashed changes
def connect() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_FILE, timeout=30.0)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA busy_timeout = 30000")
    try:
        conn.execute("PRAGMA journal_mode = WAL")
        conn.execute("PRAGMA synchronous = NORMAL")
    except sqlite3.OperationalError:
        # Some local/WSL-backed filesystems do not reliably support switching
        # SQLite journaling mode during repeated test/bootstrap runs.
        pass
<<<<<<< Updated upstream
    ensure_demo_schema(conn)
=======
>>>>>>> Stashed changes
    return conn


def ensure_role(conn: sqlite3.Connection, role_name: str) -> int:
    row = conn.execute("SELECT role_id FROM role WHERE role_name = ?", (role_name,)).fetchone()
    if row:
        return int(row["role_id"])
    cur = conn.execute(
        "INSERT INTO role (role_name, role_description) VALUES (?, ?)",
        (role_name, f"Seeded role {role_name}"),
    )
    commit_with_retry(conn)
    return int(cur.lastrowid)


def ensure_demo_user(conn: sqlite3.Connection) -> int:
    row = conn.execute(
<<<<<<< Updated upstream
        """
        SELECT user_id
          FROM user
         WHERE lower(trim(coalesce(username, ''))) = lower(trim(?))
            OR lower(trim(coalesce(email_address, ''))) = lower(trim(?))
         ORDER BY user_id ASC
         LIMIT 1
        """,
=======
        "SELECT user_id FROM user WHERE username = ? OR email_address = ? ORDER BY user_id ASC LIMIT 1",
>>>>>>> Stashed changes
        (DEMO_USERNAME, DEMO_EMAIL),
    ).fetchone()
    if row:
        user_id = int(row["user_id"])
        conn.execute(
            """
            UPDATE user
               SET username = ?, email_address = ?, is_auth = 1
             WHERE user_id = ?
            """,
            (DEMO_USERNAME, DEMO_EMAIL, user_id),
        )
    else:
        password = bcrypt.hashpw(DEMO_PASSWORD.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
<<<<<<< Updated upstream
        try:
            cur = conn.execute(
                """
                INSERT INTO user (username, password, email_address, is_auth)
                VALUES (?, ?, ?, ?)
                """,
                (DEMO_USERNAME, password, DEMO_EMAIL, 1),
            )
            commit_with_retry(conn)
            user_id = int(cur.lastrowid)
        except sqlite3.IntegrityError:
            row = conn.execute(
                """
                SELECT user_id
                  FROM user
                 WHERE lower(trim(coalesce(username, ''))) = lower(trim(?))
                    OR lower(trim(coalesce(email_address, ''))) = lower(trim(?))
                 ORDER BY user_id ASC
                 LIMIT 1
                """,
                (DEMO_USERNAME, DEMO_EMAIL),
            ).fetchone()
            if not row:
                raise
            user_id = int(row["user_id"])
            conn.execute(
                """
                UPDATE user
                   SET username = ?, email_address = ?, is_auth = 1
                 WHERE user_id = ?
                """,
                (DEMO_USERNAME, DEMO_EMAIL, user_id),
            )
=======
        cur = conn.execute(
            """
            INSERT INTO user (username, password, email_address, is_auth)
            VALUES (?, ?, ?, ?)
            """,
            (DEMO_USERNAME, password, DEMO_EMAIL, 1),
        )
        commit_with_retry(conn)
        user_id = int(cur.lastrowid)
>>>>>>> Stashed changes

    role_id = ensure_role(conn, DEMO_ROLE)
    conn.execute(
        "INSERT OR IGNORE INTO user_role_map (user_id, role_id) VALUES (?, ?)",
        (user_id, role_id),
    )
    commit_with_retry(conn)
    return user_id


def ensure_demo_companies(conn: sqlite3.Connection) -> dict[str, int]:
    company_ids: dict[str, int] = {}
    for company in DEMO_COMPANIES:
        row = conn.execute(
            "SELECT company_id FROM companies WHERE company_name = ?",
            (company["company_name"],),
        ).fetchone()
        if row:
            company_ids[company["company_name"]] = int(row["company_id"])
            continue
        cur = conn.execute(
            """
            INSERT INTO companies (
                company_name, org_number, email_address, phone_number, address, status, notes, create_date
            ) VALUES (?, ?, ?, ?, ?, 'active', ?, ?)
            """,
            (
                company["company_name"],
                company["org_number"],
                company["email_address"],
                company["phone_number"],
                company["address"],
                "Seeded demo company",
                now_iso(),
            ),
        )
        commit_with_retry(conn)
        company_ids[company["company_name"]] = int(cur.lastrowid)
    return company_ids


def ensure_demo_clients(conn: sqlite3.Connection, company_ids: dict[str, int]) -> dict[str, int]:
    client_ids: dict[str, int] = {}
    for client in DEMO_CLIENTS:
        row = conn.execute(
            "SELECT client_id FROM clientlist WHERE email_address = ?",
            (client["email_address"],),
        ).fetchone()
        if row:
            client_ids[client["fullname"]] = int(row["client_id"])
            continue
        cur = conn.execute(
            """
            INSERT INTO clientlist (
                fullname, email_address, phone_number, status, client_type,
                company_name, company_status, contact_name, contact_email, contact_phone,
                notes, create_date, address, company_id
            ) VALUES (?, ?, ?, 'active', 'Företag', ?, 'active', ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                client["fullname"],
                client["email_address"],
                client["phone_number"],
                client["company_name"],
                client["contact_name"],
                client["contact_email"],
                client["contact_phone"],
                client["notes"],
                now_iso(),
                client["address"],
                company_ids[client["company_name"]],
            ),
        )
        commit_with_retry(conn)
        client_ids[client["fullname"]] = int(cur.lastrowid)
    return client_ids


def ensure_demo_projects(conn: sqlite3.Connection, user_id: int, client_ids: dict[str, int]) -> list[int]:
    project_ids: list[int] = []
    ordered_clients = list(client_ids.values()) or [None]
    for idx, (name, description) in enumerate(DEMO_PROJECTS):
        row = conn.execute("SELECT project_id FROM project WHERE project = ?", (name,)).fetchone()
        if row:
            project_ids.append(int(row["project_id"]))
            continue
        cur = conn.execute(
            """
            INSERT INTO project (project, description, create_date, update_date, updated_by, user_id, client_id)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                name,
                description,
                now_iso(),
                now_iso(),
                DEMO_USERNAME,
                user_id,
                ordered_clients[idx % len(ordered_clients)],
            ),
        )
        commit_with_retry(conn)
        project_ids.append(int(cur.lastrowid))
    return project_ids


def ensure_demo_project_operations(conn: sqlite3.Connection, user_id: int, project_ids: list[int]) -> None:
    if not project_ids:
        return

    project_id = project_ids[0]

    issue_row = conn.execute(
        "SELECT issue_id FROM issues WHERE project_id = ? AND issue_title = ?",
        (project_id, DEMO_PROJECT_ISSUE["title"]),
    ).fetchone()
    if not issue_row:
        issue_status_id_row = conn.execute(
            "SELECT status_id FROM project_status WHERE lower(status_name) = lower(?) ORDER BY status_id ASC LIMIT 1",
            (DEMO_PROJECT_ISSUE["status_name"],),
        ).fetchone()
        issue_status_id = int(issue_status_id_row["status_id"]) if issue_status_id_row else None
        conn.execute(
            """
            INSERT INTO issues (
                issue_title, issue_description, issue_date, issue_owner, issue_status, issue_calendar, project_id
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                DEMO_PROJECT_ISSUE["title"],
                DEMO_PROJECT_ISSUE["description"],
                DEMO_PROJECT_ISSUE["date"],
                user_id,
                issue_status_id,
                None,
                project_id,
            ),
        )

    deviation_row = conn.execute(
        "SELECT deviation_id FROM project_deviation WHERE project_id = ? AND title = ?",
        (project_id, DEMO_PROJECT_DEVIATION["title"]),
    ).fetchone()
    if deviation_row:
        deviation_id = int(deviation_row["deviation_id"])
    else:
        cur = conn.execute(
            """
            INSERT INTO project_deviation (project_id, title, description, impact, created_by)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                project_id,
                DEMO_PROJECT_DEVIATION["title"],
                DEMO_PROJECT_DEVIATION["description"],
                DEMO_PROJECT_DEVIATION["impact"],
                user_id,
            ),
        )
        deviation_id = int(cur.lastrowid)

    note_row = conn.execute(
        "SELECT note_id FROM project_deviation_note WHERE deviation_id = ? AND note = ?",
        (deviation_id, DEMO_PROJECT_DEVIATION_NOTE),
    ).fetchone()
    if not note_row:
        conn.execute(
            """
            INSERT INTO project_deviation_note (deviation_id, note, created_by)
            VALUES (?, ?, ?)
            """,
            (deviation_id, DEMO_PROJECT_DEVIATION_NOTE, user_id),
        )

    time_row = conn.execute(
        """
        SELECT time_entry_id
          FROM time_entry
         WHERE project_id = ? AND deviation_id = ? AND notes = ?
        """,
        (project_id, deviation_id, DEMO_PROJECT_TIME_ENTRY["notes"]),
    ).fetchone()
    if not time_row:
        conn.execute(
            """
            INSERT INTO time_entry (
                project_id, user_id, task_id, entry_date, hours, notes, deviation_id, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                project_id,
                user_id,
                None,
                DEMO_PROJECT_TIME_ENTRY["entry_date"],
                DEMO_PROJECT_TIME_ENTRY["hours"],
                DEMO_PROJECT_TIME_ENTRY["notes"],
                deviation_id,
                now_iso(),
                now_iso(),
            ),
        )

    diary_row = conn.execute(
        "SELECT diary_id FROM project_diary WHERE project_id = ? AND headline = ?",
        (project_id, DEMO_PROJECT_DIARY_ENTRY["headline"]),
    ).fetchone()
    if not diary_row:
        conn.execute(
            """
            INSERT INTO project_diary (
                project_id, entry_date, headline, progress_notes, safety_notes,
                blockers, crew_count, created_by, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                project_id,
                DEMO_PROJECT_DIARY_ENTRY["entry_date"],
                DEMO_PROJECT_DIARY_ENTRY["headline"],
                DEMO_PROJECT_DIARY_ENTRY["progress_notes"],
                DEMO_PROJECT_DIARY_ENTRY["safety_notes"],
                DEMO_PROJECT_DIARY_ENTRY["blockers"],
                DEMO_PROJECT_DIARY_ENTRY["crew_count"],
                user_id,
                now_iso(),
            ),
        )

    commit_with_retry(conn)


def ensure_demo_gantt_tasks(conn: sqlite3.Connection, project_ids: list[int]) -> None:
    if not project_ids:
        return

    project_id = project_ids[0]
    gantt_conn = sqlite3.connect(DB_FILE, timeout=30.0)
    gantt_conn.row_factory = sqlite3.Row
    gantt_conn.execute("PRAGMA foreign_keys = OFF")
    gantt_conn.execute("PRAGMA busy_timeout = 30000")
    try:
        for task in DEMO_GANTT_TASKS:
            row = gantt_conn.execute(
                "SELECT task_id FROM gantt_task WHERE project_id = ? AND name = ?",
                (project_id, task["name"]),
            ).fetchone()
            if row:
                gantt_conn.execute(
                    """
                    UPDATE gantt_task
                       SET start = ?, end = ?, progress = ?, assigned_to = ?, color = ?, notes = ?, sort_order = ?, type = 'task'
                     WHERE task_id = ?
                    """,
                    (
                        task["start"],
                        task["end"],
                        task["progress"],
                        task["assigned_to"],
                        task["color"],
                        task["notes"],
                        task["sort_order"],
                        int(row["task_id"]),
                    ),
                )
                continue

            gantt_conn.execute(
                """
                INSERT INTO gantt_task (
                    project_id, name, start, end, progress, assigned_to, color,
                    dependencies, notes, budget_category_id, updated_at, sort_order,
                    is_subheader, group_id, type
                ) VALUES (?, ?, ?, ?, ?, ?, ?, '', ?, NULL, ?, ?, 0, NULL, 'task')
                """,
                (
                    project_id,
                    task["name"],
                    task["start"],
                    task["end"],
                    task["progress"],
                    task["assigned_to"],
                    task["color"],
                    task["notes"],
                    now_iso(),
                    task["sort_order"],
                ),
            )

        commit_with_retry(gantt_conn)
    finally:
        gantt_conn.close()


def ensure_demo_project_budget(conn: sqlite3.Connection, user_id: int, project_ids: list[int]) -> None:
<<<<<<< Updated upstream
    ensure_demo_finance_categories(conn)
=======
>>>>>>> Stashed changes
    if len(project_ids) <= DEMO_BUDGET["project_index"]:
        return

    project_id = project_ids[DEMO_BUDGET["project_index"]]
    budget_row = conn.execute(
        """
        SELECT b.budget_id
          FROM budget b
          JOIN project p ON p.budget_id = b.budget_id
         WHERE p.project_id = ? AND b.notes = ?
        """,
        (project_id, DEMO_BUDGET["notes"]),
    ).fetchone()
    if budget_row:
        budget_id = int(budget_row["budget_id"])
    else:
        expected_revenue = DEMO_BUDGET["total_amount"] * (DEMO_BUDGET["expected_profit"] / 100.0)
        cur = conn.execute(
            """
            INSERT INTO budget (
                total_amount, currency, expected_revenue, expected_profit, fixed_costs, variable_costs,
                notes, created_at, updated_at, created_by, updated_by
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                DEMO_BUDGET["total_amount"],
                DEMO_BUDGET["currency"],
                expected_revenue,
                DEMO_BUDGET["expected_profit"],
                None,
                None,
                DEMO_BUDGET["notes"],
                now_iso(),
                now_iso(),
                user_id,
                user_id,
            ),
        )
        budget_id = int(cur.lastrowid)
        conn.execute("UPDATE project SET budget_id = ? WHERE project_id = ?", (budget_id, project_id))

    category_ids = {
        row["name"]: int(row["category_id"])
        for row in conn.execute("SELECT category_id, name FROM budget_category").fetchall()
    }

    for item in DEMO_BUDGET_ITEMS:
        category_id = category_ids.get(item["category_name"])
        if category_id is None:
            continue
        row = conn.execute(
            "SELECT budget_item_id FROM budget_item WHERE budget_id = ? AND description = ?",
            (budget_id, item["description"]),
        ).fetchone()
        if row:
            conn.execute(
                """
                UPDATE budget_item
                   SET unit_cost = ?, line_total = ?, budget_category_id = ?
                 WHERE budget_item_id = ?
                """,
                (item["unit_cost"], item["line_total"], category_id, int(row["budget_item_id"])),
            )
            continue
<<<<<<< Updated upstream
        budget_item_columns = {row["name"] for row in conn.execute("PRAGMA table_info(budget_item)").fetchall()}
        if "item_name" in budget_item_columns:
            conn.execute(
                """
                INSERT INTO budget_item (
                    budget_id, item_name, category, description, unit, quantity, unit_cost, line_total, budget_category_id
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    budget_id,
                    item["description"],
                    item["category_name"],
                    item["description"],
                    "st",
                    1,
                    item["unit_cost"],
                    item["line_total"],
                    category_id,
                ),
            )
        else:
            conn.execute(
                """
                INSERT INTO budget_item (budget_id, description, unit_cost, line_total, budget_category_id)
                VALUES (?, ?, ?, ?, ?)
                """,
                (budget_id, item["description"], item["unit_cost"], item["line_total"], category_id),
            )
=======
        conn.execute(
            """
            INSERT INTO budget_item (budget_id, description, unit_cost, line_total, budget_category_id)
            VALUES (?, ?, ?, ?, ?)
            """,
            (budget_id, item["description"], item["unit_cost"], item["line_total"], category_id),
        )
>>>>>>> Stashed changes

    commit_with_retry(conn)


def ensure_demo_project_cost_estimate(conn: sqlite3.Connection, user_id: int, project_ids: list[int]) -> None:
<<<<<<< Updated upstream
    ensure_demo_finance_categories(conn)
=======
>>>>>>> Stashed changes
    if len(project_ids) <= DEMO_COST_ESTIMATE["project_index"]:
        return

    project_id = project_ids[DEMO_COST_ESTIMATE["project_index"]]
    ce_row = conn.execute(
        """
        SELECT ce.cost_estimate_id
          FROM cost_estimate ce
          JOIN project p ON p.cost_estimate_id = ce.cost_estimate_id
         WHERE p.project_id = ? AND ce.notes = ?
        """,
        (project_id, DEMO_COST_ESTIMATE["notes"]),
    ).fetchone()
    if ce_row:
        cost_estimate_id = int(ce_row["cost_estimate_id"])
    else:
        cur = conn.execute(
            """
            INSERT INTO cost_estimate (
                total_amount, currency, net_amount, operating_cost, admin_cost, business_expenses,
                overhead_percent, overhead_amount, markup_percent, markup_amount, notes,
                created_at, updated_at, created_by, updated_by
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                DEMO_COST_ESTIMATE["total_amount"],
                DEMO_COST_ESTIMATE["currency"],
                None,
                None,
                None,
                None,
                None,
                None,
                None,
                None,
                DEMO_COST_ESTIMATE["notes"],
                now_iso(),
                now_iso(),
                user_id,
                user_id,
            ),
        )
        cost_estimate_id = int(cur.lastrowid)
        conn.execute("UPDATE project SET cost_estimate_id = ? WHERE project_id = ?", (cost_estimate_id, project_id))

    cost_category_ids = {
        row["name"]: int(row["category_id"])
        for row in conn.execute("SELECT category_id, name FROM cost_category").fetchall()
    }

    for item in DEMO_COST_ESTIMATE_ITEMS:
        category_id = cost_category_ids.get(item["cost_category_name"])
        if category_id is None:
            continue
        row = conn.execute(
            "SELECT cost_estimate_item_id FROM cost_estimate_item WHERE cost_estimate_id = ? AND item_name = ?",
            (cost_estimate_id, item["item_name"]),
        ).fetchone()
        if row:
            conn.execute(
                """
                UPDATE cost_estimate_item
                   SET item_description = ?, item_category = ?, unit = ?, quantity = ?, unit_cost = ?, line_total = ?
                 WHERE cost_estimate_item_id = ?
                """,
                (
                    item["item_description"],
                    str(category_id),
                    item["unit"],
                    item["quantity"],
                    item["unit_cost"],
                    item["line_total"],
                    int(row["cost_estimate_item_id"]),
                ),
            )
            continue
        conn.execute(
            """
            INSERT INTO cost_estimate_item (
                cost_estimate_id, item_name, item_description, item_category, unit, quantity, unit_cost, line_total
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                cost_estimate_id,
                item["item_name"],
                item["item_description"],
                str(category_id),
                item["unit"],
                item["quantity"],
                item["unit_cost"],
                item["line_total"],
            ),
        )

    commit_with_retry(conn)


def ensure_demo_incoming_invoice_flow(conn: sqlite3.Connection, user_id: int, project_ids: list[int]) -> None:
    if len(project_ids) <= DEMO_COST_ESTIMATE["project_index"]:
        return

    project_id = project_ids[DEMO_COST_ESTIMATE["project_index"]]
    account_row = conn.execute(
        "SELECT account_number FROM account WHERE is_active = 1 AND kind = 'main' ORDER BY account_number ASC LIMIT 1"
    ).fetchone()
    account_number = str(account_row["account_number"]) if account_row else "1000"

    for invoice in DEMO_INCOMING_INVOICES:
        row = conn.execute(
            "SELECT incoming_id FROM incoming_invoice WHERE supplier_name = ?",
            (invoice["supplier_name"],),
        ).fetchone()
        if row:
            incoming_id = int(row["incoming_id"])
            conn.execute(
                """
                UPDATE incoming_invoice
                   SET status = ?, supplier_email = ?, amount = ?, currency = ?, due_date = ?, updated_at = ?,
                       approved_project_id = ?, approved_account_number = ?, approved_at = ?, approved_by = ?, approved_note = ?
                 WHERE incoming_id = ?
                """,
                (
                    invoice["status"],
                    invoice["supplier_email"],
                    invoice["amount"],
                    invoice["currency"],
                    invoice["due_date"],
                    now_iso(),
                    project_id if invoice["approved"] else None,
                    account_number if invoice["approved"] else None,
                    now_iso() if invoice["approved"] else None,
                    user_id if invoice["approved"] else None,
                    "Seeded approved incoming invoice" if invoice["approved"] else None,
                    incoming_id,
                ),
            )
        else:
            cur = conn.execute(
                """
                INSERT INTO incoming_invoice (
                    status, supplier_name, supplier_email, amount, currency, due_date,
                    received_at, created_by, created_at, updated_at, current_version,
                    pdf_relpath, approved_account_number, approved_project_id, approved_at, approved_by, approved_note
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 0, '', ?, ?, ?, ?, ?)
                """,
                (
                    invoice["status"],
                    invoice["supplier_name"],
                    invoice["supplier_email"],
                    invoice["amount"],
                    invoice["currency"],
                    invoice["due_date"],
                    now_iso(),
                    user_id,
                    now_iso(),
                    now_iso(),
                    account_number if invoice["approved"] else None,
                    project_id if invoice["approved"] else None,
                    now_iso() if invoice["approved"] else None,
                    user_id if invoice["approved"] else None,
                    "Seeded approved incoming invoice" if invoice["approved"] else None,
                ),
            )
            incoming_id = int(cur.lastrowid)

        conn.execute(
            """
            INSERT INTO incoming_invoice_workflow (
                incoming_id, project_id, detected_project_id, team_leader_user_id, project_manager_user_id,
                ceo_user_id, current_step, state, assigned_to_user_id, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(incoming_id) DO UPDATE SET
                project_id=excluded.project_id,
                detected_project_id=excluded.detected_project_id,
                team_leader_user_id=excluded.team_leader_user_id,
                project_manager_user_id=excluded.project_manager_user_id,
                ceo_user_id=excluded.ceo_user_id,
                current_step=excluded.current_step,
                state=excluded.state,
                assigned_to_user_id=excluded.assigned_to_user_id,
                updated_at=excluded.updated_at
            """,
            (
                incoming_id,
                project_id,
                project_id,
                user_id,
                user_id,
                user_id,
                invoice["current_step"],
                invoice["workflow_state"],
                user_id,
                now_iso(),
                now_iso(),
            ),
        )

        if invoice["approved"] and invoice["allocation_amount"] is not None:
            allocation_row = conn.execute(
                "SELECT allocation_id FROM incoming_invoice_allocation WHERE incoming_id = ? AND is_active = 1",
                (incoming_id,),
            ).fetchone()
            if allocation_row:
                conn.execute(
                    """
                    UPDATE incoming_invoice_allocation
                       SET project_id = ?, account_number = ?, amount = ?, currency = ?, note = ?, created_by = ?, created_at = ?, cost_category_id = NULL
                     WHERE allocation_id = ?
                    """,
                    (
                        project_id,
                        account_number,
                        invoice["allocation_amount"],
                        invoice["currency"],
                        "Seeded allocation for project economy demo",
                        user_id,
                        now_iso(),
                        int(allocation_row["allocation_id"]),
                    ),
                )
            else:
                conn.execute(
                    """
                    INSERT INTO incoming_invoice_allocation (
                        incoming_id, project_id, account_number, amount, currency, note, is_active, created_by, created_at, cost_category_id
                    ) VALUES (?, ?, ?, ?, ?, ?, 1, ?, ?, NULL)
                    """,
                    (
                        incoming_id,
                        project_id,
                        account_number,
                        invoice["allocation_amount"],
                        invoice["currency"],
                        "Seeded allocation for project economy demo",
                        user_id,
                        now_iso(),
                    ),
                )

    commit_with_retry(conn)


def ensure_demo_contacts(conn: sqlite3.Connection, client_ids: dict[str, int], company_ids: dict[str, int]) -> list[int]:
    contact_ids: list[int] = []
    for contact in DEMO_CONTACTS:
        row = conn.execute(
            "SELECT contact_id FROM client_contacts WHERE email = ?",
            (contact["email"],),
        ).fetchone()
        if row:
            contact_ids.append(int(row["contact_id"]))
            continue
        cur = conn.execute(
            """
            INSERT INTO client_contacts (
                client_id, company_id, full_name, role_title, email, phone,
                is_primary, decision_level, notes
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                client_ids[contact["client_name"]],
                company_ids[contact["company_name"]],
                contact["full_name"],
                contact["role_title"],
                contact["email"],
                contact["phone"],
                contact["is_primary"],
                contact["decision_level"],
                contact["notes"],
            ),
        )
        commit_with_retry(conn)
        contact_ids.append(int(cur.lastrowid))
    return contact_ids


def ensure_demo_contracts(conn: sqlite3.Connection, client_ids: dict[str, int], company_ids: dict[str, int]) -> list[int]:
    contract_ids: list[int] = []
    for contract in DEMO_CONTRACTS:
        row = conn.execute(
            "SELECT contract_id FROM client_contracts WHERE title = ?",
            (contract["title"],),
        ).fetchone()
        if row:
            contract_ids.append(int(row["contract_id"]))
            continue
        cur = conn.execute(
            """
            INSERT INTO client_contracts (
                client_id, company_id, title, contract_type, status,
                start_date, end_date, renewal_notice_days, contract_value,
                billing_model, payment_terms, scope_summary, risk_notes
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                client_ids[contract["client_name"]],
                company_ids[contract["company_name"]],
                contract["title"],
                contract["contract_type"],
                contract["status"],
                contract["start_date"],
                contract["end_date"],
                contract["renewal_notice_days"],
                contract["contract_value"],
                contract["billing_model"],
                contract["payment_terms"],
                contract["scope_summary"],
                contract["risk_notes"],
            ),
        )
        commit_with_retry(conn)
        contract_ids.append(int(cur.lastrowid))
    return contract_ids


def ensure_demo_opportunities(conn: sqlite3.Connection, client_ids: dict[str, int], company_ids: dict[str, int]) -> list[int]:
    opportunity_ids: list[int] = []
    for opportunity in DEMO_OPPORTUNITIES:
        row = conn.execute(
            "SELECT opportunity_id FROM client_opportunities WHERE project_name = ?",
            (opportunity["project_name"],),
        ).fetchone()
        if row:
            opportunity_ids.append(int(row["opportunity_id"]))
            continue
        cur = conn.execute(
            """
            INSERT INTO client_opportunities (
                client_id, company_id, project_name, stage, probability,
                estimated_value, expected_start_date, decision_date, priority, notes
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                client_ids[opportunity["client_name"]],
                company_ids[opportunity["company_name"]],
                opportunity["project_name"],
                opportunity["stage"],
                opportunity["probability"],
                opportunity["estimated_value"],
                opportunity["expected_start_date"],
                opportunity["decision_date"],
                opportunity["priority"],
                opportunity["notes"],
            ),
        )
        commit_with_retry(conn)
        opportunity_ids.append(int(cur.lastrowid))
    return opportunity_ids


<<<<<<< Updated upstream
def ensure_demo_hr_tables(conn: sqlite3.Connection) -> None:
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS hr_employee (
            employee_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            first_name TEXT NOT NULL,
            last_name TEXT NOT NULL,
            email TEXT,
            department TEXT,
            title TEXT,
            status TEXT DEFAULT 'active',
            hire_date TEXT,
            manager_id INTEGER,
            created_at TEXT,
            updated_at TEXT
        )
        """
    )
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS hr_leave_request (
            leave_id INTEGER PRIMARY KEY AUTOINCREMENT,
            employee_id INTEGER,
            start_date TEXT NOT NULL,
            end_date TEXT NOT NULL,
            leave_type TEXT,
            status TEXT DEFAULT 'pending',
            reason TEXT,
            created_at TEXT,
            updated_at TEXT
        )
        """
    )
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS hr_case (
            case_id INTEGER PRIMARY KEY AUTOINCREMENT,
            employee_id INTEGER,
            title TEXT NOT NULL,
            status TEXT DEFAULT 'open',
            priority TEXT DEFAULT 'medium',
            assigned_to INTEGER,
            description TEXT,
            created_at TEXT,
            updated_at TEXT
        )
        """
    )
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS hr_onboarding_template (
            template_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            description TEXT,
            created_at TEXT,
            updated_at TEXT
        )
        """
    )
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS hr_time_entry (
            time_id INTEGER PRIMARY KEY AUTOINCREMENT,
            employee_id INTEGER,
            entry_date TEXT NOT NULL,
            hours REAL NOT NULL,
            notes TEXT,
            created_at TEXT,
            updated_at TEXT
        )
        """
    )
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS hr_document (
            document_id INTEGER PRIMARY KEY AUTOINCREMENT,
            employee_id INTEGER,
            file_name TEXT NOT NULL,
            file_path TEXT NOT NULL,
            visibility TEXT DEFAULT 'internal',
            uploaded_by INTEGER,
            uploaded_at TEXT,
            created_at TEXT,
            updated_at TEXT
        )
        """
    )


def ensure_demo_finance_categories(conn: sqlite3.Connection) -> None:
    upsert_budget_categories(conn)
    upsert_cost_categories(conn)
    budget_item_columns = {row["name"] for row in conn.execute("PRAGMA table_info(budget_item)").fetchall()}
    if "budget_category_id" not in budget_item_columns:
        conn.execute("ALTER TABLE budget_item ADD COLUMN budget_category_id INTEGER")
    conn.execute(
        """
        INSERT OR IGNORE INTO account (account_number, name, kind, is_active, created_at, updated_at)
        VALUES (?, ?, ?, 1, ?, ?)
        """,
        ("1000", "DEMO Huvudkonto", "main", now_iso(), now_iso()),
    )
    conn.execute(
        """
        INSERT OR IGNORE INTO account (account_number, name, kind, is_active, created_at, updated_at)
        VALUES (?, ?, ?, 1, ?, ?)
        """,
        ("4010", "DEMO Materialkonto", "cost", now_iso(), now_iso()),
    )
    commit_with_retry(conn)


def ensure_demo_hr(conn: sqlite3.Connection, user_id: int) -> list[int]:
    ensure_demo_hr_tables(conn)
=======
def ensure_demo_hr(conn: sqlite3.Connection, user_id: int) -> list[int]:
>>>>>>> Stashed changes
    employee_ids: list[int] = []
    manager_id: int | None = None
    for first_name, last_name, email, department, title in DEMO_EMPLOYEES:
        row = conn.execute("SELECT employee_id FROM hr_employee WHERE email = ?", (email,)).fetchone()
        if row:
            employee_id = int(row["employee_id"])
        else:
            cur = conn.execute(
                """
                INSERT INTO hr_employee (
                    user_id, first_name, last_name, email, department, title, status, hire_date, manager_id,
                    created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, 'active', ?, ?, ?, ?)
                """,
                (
                    user_id,
                    first_name,
                    last_name,
                    email,
                    department,
                    title,
                    now_iso()[:10],
                    manager_id,
                    now_iso(),
                    now_iso(),
                ),
            )
            commit_with_retry(conn)
            employee_id = int(cur.lastrowid)
        if manager_id is None:
            manager_id = employee_id
        employee_ids.append(employee_id)

    leave_exists = conn.execute(
        "SELECT leave_id FROM hr_leave_request WHERE reason = ?",
        ("Seeded demo leave request",),
    ).fetchone()
    if not leave_exists and employee_ids:
        conn.execute(
            """
            INSERT INTO hr_leave_request (
                employee_id, start_date, end_date, leave_type, status, reason, created_at, updated_at
            ) VALUES (?, ?, ?, 'semester', 'pending', ?, ?, ?)
            """,
            (
                employee_ids[1 % len(employee_ids)],
                (datetime.now(timezone.utc) + timedelta(days=14)).date().isoformat(),
                (datetime.now(timezone.utc) + timedelta(days=18)).date().isoformat(),
                "Seeded demo leave request",
                now_iso(),
                now_iso(),
            ),
        )

    case_exists = conn.execute(
        "SELECT case_id FROM hr_case WHERE title = ?",
        ("DEMO Arbetsmiljo uppfoljning",),
    ).fetchone()
    if not case_exists and employee_ids:
        conn.execute(
            """
            INSERT INTO hr_case (
                employee_id, title, status, priority, assigned_to, description, created_at, updated_at
            ) VALUES (?, ?, 'open', 'medium', ?, ?, ?, ?)
            """,
            (
                employee_ids[0],
                "DEMO Arbetsmiljo uppfoljning",
                employee_ids[0],
                "Seeded demo case for HR overview",
                now_iso(),
                now_iso(),
            ),
        )

    onboarding_exists = conn.execute(
        "SELECT template_id FROM hr_onboarding_template WHERE name = ?",
        ("DEMO Onboarding",),
    ).fetchone()
    if not onboarding_exists:
        conn.execute(
            """
            INSERT INTO hr_onboarding_template (name, description, created_at, updated_at)
            VALUES (?, ?, ?, ?)
            """,
            ("DEMO Onboarding", "Seeded demo onboarding template", now_iso(), now_iso()),
        )

    commit_with_retry(conn)
    return employee_ids


def ensure_demo_dashboard(conn: sqlite3.Connection, user_id: int) -> int:
    row = conn.execute("SELECT dashboard_id FROM dashboards WHERE slug = ?", (DEMO_DASHBOARD_SLUG,)).fetchone()
    if row:
        return int(row["dashboard_id"])
    cur = conn.execute(
        """
        INSERT INTO dashboards (
            owner_user_id, name, description, slug, layout_version, theme_variant, is_archived, created_at, updated_at
        ) VALUES (?, ?, ?, ?, 1, 'dark-blue', 0, ?, ?)
        """,
        (
            user_id,
            DEMO_DASHBOARD_NAME,
            "Seeded dashboard for prototype demo",
            DEMO_DASHBOARD_SLUG,
            now_iso(),
            now_iso(),
        ),
    )
    dashboard_id = int(cur.lastrowid)
    conn.execute(
        """
        INSERT INTO dashboard_widgets (
            dashboard_id, widget_type, title, subtitle, position_json, options_json,
            refresh_seconds, data_source_key, is_hidden, created_at, updated_at
        ) VALUES (?, 'metric', 'Projektoversikt', 'Seedad demo-widget', ?, ?, 60, 'projects.active', 0, ?, ?)
        """,
        (
            dashboard_id,
            json.dumps({"x": 0, "y": 0, "w": 6, "h": 4}),
            json.dumps({"metric": "project_active_count"}),
            now_iso(),
            now_iso(),
        ),
    )
    commit_with_retry(conn)
    return dashboard_id


def ensure_demo_invoice(conn: sqlite3.Connection, user_id: int, project_ids: list[int]) -> int | None:
    if not project_ids:
        return None
    row = conn.execute(
        "SELECT invoice_id FROM outgoing_invoice WHERE invoice_number = ?",
        (DEMO_INVOICE_NUMBER,),
    ).fetchone()
    if row:
        return int(row["invoice_id"])

    project_id = project_ids[0]
    customer_name = DEMO_COMPANIES[0]["company_name"]
    customer_email = DEMO_COMPANIES[0]["email_address"]
    issue_date = datetime.now(timezone.utc).date().isoformat()
    due_date = (datetime.now(timezone.utc) + timedelta(days=30)).date().isoformat()
    cur = conn.execute(
        """
        INSERT INTO outgoing_invoice (
            project_id, status, invoice_number, customer_name, customer_email, currency,
            vat_rate, discount_rate, notes, issue_date, due_date, created_by, created_at, updated_at,
            current_version, total_net, total_vat, total_gross
        ) VALUES (?, 'draft', ?, ?, ?, 'SEK', 25, 0, ?, ?, ?, ?, ?, ?, 1, ?, ?, ?)
        """,
        (
            project_id,
            DEMO_INVOICE_NUMBER,
            customer_name,
            customer_email,
            "Seeded prototype invoice",
            issue_date,
            due_date,
            user_id,
            now_iso(),
            now_iso(),
            100000.0,
            25000.0,
            125000.0,
        ),
    )
    invoice_id = int(cur.lastrowid)
    conn.executemany(
        """
        INSERT INTO outgoing_invoice_line (
            invoice_id, line_type, source_id, description, quantity, unit, unit_price, vat_rate, sort_order
        ) VALUES (?, 'manual', NULL, ?, ?, 'st', ?, 25, ?)
        """,
        [
            (invoice_id, "Projektering och planering", 1, 25000.0, 0),
            (invoice_id, "Material och inkop", 1, 50000.0, 1),
            (invoice_id, "Projektledning", 1, 25000.0, 2),
        ],
    )
    conn.execute(
        """
        INSERT INTO outgoing_invoice_version (
            invoice_id, version, snapshot_json, pdf_relpath, pdf_sha256, created_by, created_at
        ) VALUES (?, 1, ?, '', '', ?, ?)
        """,
        (
            invoice_id,
            json.dumps({"invoice_number": DEMO_INVOICE_NUMBER, "total_gross": 125000.0}),
            user_id,
            now_iso(),
        ),
    )
    commit_with_retry(conn)
    return invoice_id


def reset_demo_data(conn: sqlite3.Connection) -> None:
    conn.execute("PRAGMA foreign_keys = OFF")
<<<<<<< Updated upstream
    ensure_demo_hr_tables(conn)
=======
>>>>>>> Stashed changes

    project_ids = [
        int(row["project_id"])
        for row in conn.execute("SELECT project_id FROM project WHERE project LIKE 'DEMO - %'").fetchall()
    ]
    deviation_ids = [
        int(row["deviation_id"])
        for row in conn.execute(
            "SELECT deviation_id FROM project_deviation WHERE title = ?",
            (DEMO_PROJECT_DEVIATION["title"],),
        ).fetchall()
    ]

    if deviation_ids:
        conn.executemany(
            "DELETE FROM project_deviation_note WHERE deviation_id = ?",
            [(deviation_id,) for deviation_id in deviation_ids],
        )
        conn.executemany("DELETE FROM time_entry WHERE deviation_id = ?", [(deviation_id,) for deviation_id in deviation_ids])
    if project_ids:
        conn.executemany("DELETE FROM issues WHERE project_id = ?", [(project_id,) for project_id in project_ids])
        conn.executemany("DELETE FROM project_diary WHERE project_id = ?", [(project_id,) for project_id in project_ids])
        conn.executemany("DELETE FROM time_entry WHERE project_id = ?", [(project_id,) for project_id in project_ids])
        conn.executemany("DELETE FROM project_deviation WHERE project_id = ?", [(project_id,) for project_id in project_ids])
        conn.executemany("DELETE FROM gantt_task WHERE project_id = ? AND name LIKE 'DEMO Gantt %'", [(project_id,) for project_id in project_ids])
    budget_ids = [
        int(row["budget_id"])
        for row in conn.execute("SELECT budget_id FROM budget WHERE notes = ?", (DEMO_BUDGET["notes"],)).fetchall()
    ]
    if budget_ids:
        conn.executemany("DELETE FROM budget_item WHERE budget_id = ?", [(budget_id,) for budget_id in budget_ids])
        conn.executemany("UPDATE project SET budget_id = NULL WHERE budget_id = ?", [(budget_id,) for budget_id in budget_ids])
        conn.executemany("DELETE FROM budget WHERE budget_id = ?", [(budget_id,) for budget_id in budget_ids])
    cost_estimate_ids = [
        int(row["cost_estimate_id"])
        for row in conn.execute("SELECT cost_estimate_id FROM cost_estimate WHERE notes = ?", (DEMO_COST_ESTIMATE["notes"],)).fetchall()
    ]
    if cost_estimate_ids:
        conn.executemany("DELETE FROM cost_estimate_item WHERE cost_estimate_id = ?", [(cost_estimate_id,) for cost_estimate_id in cost_estimate_ids])
        conn.executemany(
            "UPDATE project SET cost_estimate_id = NULL WHERE cost_estimate_id = ?",
            [(cost_estimate_id,) for cost_estimate_id in cost_estimate_ids],
        )
        conn.executemany("DELETE FROM cost_estimate WHERE cost_estimate_id = ?", [(cost_estimate_id,) for cost_estimate_id in cost_estimate_ids])
    incoming_ids = [
        int(row["incoming_id"])
        for row in conn.execute("SELECT incoming_id FROM incoming_invoice WHERE supplier_name LIKE 'DEMO Incoming %'").fetchall()
    ]
    if incoming_ids:
        conn.executemany("DELETE FROM incoming_invoice_allocation WHERE incoming_id = ?", [(incoming_id,) for incoming_id in incoming_ids])
        conn.executemany("DELETE FROM incoming_invoice_workflow WHERE incoming_id = ?", [(incoming_id,) for incoming_id in incoming_ids])
        conn.executemany("DELETE FROM incoming_invoice WHERE incoming_id = ?", [(incoming_id,) for incoming_id in incoming_ids])

    invoice_ids = [
        int(row["invoice_id"])
        for row in conn.execute(
            "SELECT invoice_id FROM outgoing_invoice WHERE invoice_number = ?",
            (DEMO_INVOICE_NUMBER,),
        ).fetchall()
    ]
    for invoice_id in invoice_ids:
        conn.execute("DELETE FROM outgoing_invoice_version WHERE invoice_id = ?", (invoice_id,))
        conn.execute("DELETE FROM outgoing_invoice_line WHERE invoice_id = ?", (invoice_id,))
        conn.execute("DELETE FROM outgoing_invoice WHERE invoice_id = ?", (invoice_id,))

    dashboard_ids = [
        int(row["dashboard_id"])
        for row in conn.execute("SELECT dashboard_id FROM dashboards WHERE slug = ?", (DEMO_DASHBOARD_SLUG,)).fetchall()
    ]
    for dashboard_id in dashboard_ids:
        conn.execute("DELETE FROM dashboard_permissions WHERE dashboard_id = ?", (dashboard_id,))
        conn.execute("DELETE FROM dashboard_widgets WHERE dashboard_id = ?", (dashboard_id,))
        conn.execute("DELETE FROM dashboards WHERE dashboard_id = ?", (dashboard_id,))

    conn.execute("DELETE FROM hr_leave_request WHERE reason = ?", ("Seeded demo leave request",))
    conn.execute("DELETE FROM hr_case WHERE title = ?", ("DEMO Arbetsmiljo uppfoljning",))
    conn.execute("DELETE FROM hr_onboarding_template WHERE name = ?", ("DEMO Onboarding",))
    conn.execute("DELETE FROM hr_employee WHERE email LIKE 'demo.%@kalkyl.local'")

    conn.execute("DELETE FROM project WHERE project LIKE 'DEMO - %'")
    conn.execute("DELETE FROM client_opportunities WHERE project_name LIKE 'DEMO %'")
    conn.execute("DELETE FROM client_contracts WHERE title LIKE 'DEMO %'")
    conn.execute("DELETE FROM client_contacts WHERE email LIKE 'kontakt.%@kalkyl.local'")
    conn.execute("DELETE FROM clientlist WHERE email_address LIKE '%demo@kalkyl.local' OR email_address LIKE '%.demo@kalkyl.local'")
    conn.execute("DELETE FROM companies WHERE company_name LIKE 'DEMO %'")

    conn.execute(
<<<<<<< Updated upstream
        """
        DELETE FROM user_role_map
         WHERE user_id IN (
            SELECT user_id
              FROM user
             WHERE lower(trim(coalesce(username, ''))) = lower(trim(?))
         )
        """,
        (DEMO_USERNAME,),
    )
    conn.execute(
        """
        DELETE FROM user_role_map
         WHERE user_id IN (
            SELECT user_id
              FROM user
             WHERE lower(trim(coalesce(username, ''))) = lower(trim(?))
                OR lower(trim(coalesce(email_address, ''))) = lower(trim(?))
         )
        """,
        (DEMO_USERNAME, DEMO_EMAIL),
    )
    conn.execute(
        """
        DELETE FROM user
         WHERE lower(trim(coalesce(username, ''))) = lower(trim(?))
            OR lower(trim(coalesce(email_address, ''))) = lower(trim(?))
        """,
        (DEMO_USERNAME, DEMO_EMAIL),
    )
=======
        "DELETE FROM user_role_map WHERE user_id IN (SELECT user_id FROM user WHERE username = ?)",
        (DEMO_USERNAME,),
    )
    conn.execute(
        "DELETE FROM user_role_map WHERE user_id IN (SELECT user_id FROM user WHERE username = ? OR email_address = ?)",
        (DEMO_USERNAME, DEMO_EMAIL),
    )
    conn.execute("DELETE FROM user WHERE username = ? OR email_address = ?", (DEMO_USERNAME, DEMO_EMAIL))
>>>>>>> Stashed changes
    commit_with_retry(conn)
    conn.execute("PRAGMA foreign_keys = ON")


def demo_status(conn: sqlite3.Connection) -> dict[str, int]:
<<<<<<< Updated upstream
    ensure_demo_hr_tables(conn)
=======
>>>>>>> Stashed changes
    return {
        "users": int(conn.execute("SELECT COUNT(*) FROM user WHERE username = ?", (DEMO_USERNAME,)).fetchone()[0]),
        "companies": int(conn.execute("SELECT COUNT(*) FROM companies WHERE company_name LIKE 'DEMO %'").fetchone()[0]),
        "clients": int(
            conn.execute(
                "SELECT COUNT(*) FROM clientlist WHERE email_address LIKE '%demo@kalkyl.local' OR email_address LIKE '%.demo@kalkyl.local'"
            ).fetchone()[0]
        ),
        "contacts": int(conn.execute("SELECT COUNT(*) FROM client_contacts WHERE email LIKE 'kontakt.%@kalkyl.local'").fetchone()[0]),
        "contracts": int(conn.execute("SELECT COUNT(*) FROM client_contracts WHERE title LIKE 'DEMO %'").fetchone()[0]),
        "opportunities": int(conn.execute("SELECT COUNT(*) FROM client_opportunities WHERE project_name LIKE 'DEMO %'").fetchone()[0]),
        "projects": int(conn.execute("SELECT COUNT(*) FROM project WHERE project LIKE 'DEMO - %'").fetchone()[0]),
        "project_issues": int(conn.execute("SELECT COUNT(*) FROM issues WHERE issue_title = ?", (DEMO_PROJECT_ISSUE["title"],)).fetchone()[0]),
        "project_deviations": int(
            conn.execute("SELECT COUNT(*) FROM project_deviation WHERE title = ?", (DEMO_PROJECT_DEVIATION["title"],)).fetchone()[0]
        ),
        "deviation_notes": int(
            conn.execute("SELECT COUNT(*) FROM project_deviation_note WHERE note = ?", (DEMO_PROJECT_DEVIATION_NOTE,)).fetchone()[0]
        ),
        "project_time_entries": int(
            conn.execute("SELECT COUNT(*) FROM time_entry WHERE notes = ?", (DEMO_PROJECT_TIME_ENTRY["notes"],)).fetchone()[0]
        ),
        "project_diary_entries": int(
            conn.execute("SELECT COUNT(*) FROM project_diary WHERE headline = ?", (DEMO_PROJECT_DIARY_ENTRY["headline"],)).fetchone()[0]
        ),
        "project_gantt_tasks": int(conn.execute("SELECT COUNT(*) FROM gantt_task WHERE name LIKE 'DEMO Gantt %'").fetchone()[0]),
        "project_budgets": int(conn.execute("SELECT COUNT(*) FROM budget WHERE notes = ?", (DEMO_BUDGET["notes"],)).fetchone()[0]),
        "budget_items": int(conn.execute("SELECT COUNT(*) FROM budget_item WHERE description LIKE 'DEMO Budget %'").fetchone()[0]),
        "project_cost_estimates": int(
            conn.execute("SELECT COUNT(*) FROM cost_estimate WHERE notes = ?", (DEMO_COST_ESTIMATE["notes"],)).fetchone()[0]
        ),
        "cost_estimate_items": int(
            conn.execute("SELECT COUNT(*) FROM cost_estimate_item WHERE item_name LIKE 'DEMO CE %'").fetchone()[0]
        ),
        "incoming_invoices": int(conn.execute("SELECT COUNT(*) FROM incoming_invoice WHERE supplier_name LIKE 'DEMO Incoming %'").fetchone()[0]),
        "incoming_pending_workflows": int(
            conn.execute(
                """
                SELECT COUNT(*)
                  FROM incoming_invoice_workflow w
                  JOIN incoming_invoice i ON i.incoming_id = w.incoming_id
                 WHERE w.state = 'pending'
                   AND i.supplier_name LIKE 'DEMO Incoming %'
                """
            ).fetchone()[0]
        ),
        "incoming_allocations": int(
            conn.execute("SELECT COUNT(*) FROM incoming_invoice_allocation WHERE note = ?", ("Seeded allocation for project economy demo",)).fetchone()[0]
        ),
        "employees": int(conn.execute("SELECT COUNT(*) FROM hr_employee WHERE email LIKE 'demo.%@kalkyl.local'").fetchone()[0]),
        "leave_requests": int(conn.execute("SELECT COUNT(*) FROM hr_leave_request WHERE reason = ?", ("Seeded demo leave request",)).fetchone()[0]),
        "cases": int(conn.execute("SELECT COUNT(*) FROM hr_case WHERE title = ?", ("DEMO Arbetsmiljo uppfoljning",)).fetchone()[0]),
        "onboarding_templates": int(conn.execute("SELECT COUNT(*) FROM hr_onboarding_template WHERE name = ?", ("DEMO Onboarding",)).fetchone()[0]),
        "dashboards": int(conn.execute("SELECT COUNT(*) FROM dashboards WHERE slug = ?", (DEMO_DASHBOARD_SLUG,)).fetchone()[0]),
        "invoices": int(conn.execute("SELECT COUNT(*) FROM outgoing_invoice WHERE invoice_number = ?", (DEMO_INVOICE_NUMBER,)).fetchone()[0]),
    }


def seed_demo_data(conn: sqlite3.Connection) -> None:
<<<<<<< Updated upstream
    ensure_demo_hr_tables(conn)
=======
>>>>>>> Stashed changes
    user_id = ensure_demo_user(conn)
    company_ids = ensure_demo_companies(conn)
    client_ids = ensure_demo_clients(conn, company_ids)
    ensure_demo_contacts(conn, client_ids, company_ids)
    ensure_demo_contracts(conn, client_ids, company_ids)
    ensure_demo_opportunities(conn, client_ids, company_ids)
    project_ids = ensure_demo_projects(conn, user_id, client_ids)
    ensure_demo_gantt_tasks(conn, project_ids)
    ensure_demo_project_budget(conn, user_id, project_ids)
    ensure_demo_project_cost_estimate(conn, user_id, project_ids)
    ensure_demo_incoming_invoice_flow(conn, user_id, project_ids)
    ensure_demo_project_operations(conn, user_id, project_ids)
    ensure_demo_hr(conn, user_id)
    ensure_demo_dashboard(conn, user_id)
    ensure_demo_invoice(conn, user_id, project_ids)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Manage prototype demo data.")
    parser.add_argument("command", choices=["status", "seed", "reset"], help="Action to run")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    with connect() as conn:
        if args.command == "status":
            print(json.dumps(demo_status(conn), ensure_ascii=True, indent=2))
            return 0
        if args.command == "reset":
            reset_demo_data(conn)
            print(json.dumps(demo_status(conn), ensure_ascii=True, indent=2))
            return 0
        if args.command == "seed":
            seed_demo_data(conn)
            print(json.dumps(demo_status(conn), ensure_ascii=True, indent=2))
            print(f"Demo login: {DEMO_USERNAME} / {DEMO_PASSWORD}")
            return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
