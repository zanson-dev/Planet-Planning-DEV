"""
Populate planet_planner.sqlite with demo data.

This script is idempotent: it uses INSERT OR IGNORE / lookups so you can run
it multiple times without creating duplicates. Password for all demo users:
`password123`.
"""

import os
import sqlite3
from datetime import datetime, timedelta

import bcrypt

try:
    # Prefer the app config so we use the same DB path as the app
    from app.config import DB_FILE
except Exception:
    # Fallback to the common relative path
    DB_FILE = os.path.join(os.path.dirname(__file__), "..", "app", "database", "planet_planner.sqlite")
    DB_FILE = os.path.abspath(DB_FILE)


def connect():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def upsert(conn, select_sql, select_args, insert_sql, insert_args):
    row = conn.execute(select_sql, select_args).fetchone()
    if row:
        return row[0]
    cur = conn.execute(insert_sql, insert_args)
    conn.commit()
    return cur.lastrowid


def seed_lookup_tables(conn):
    area_type_ids = {}
    for name in ["Urban", "Industrial", "Rural"]:
        area_type_ids[name] = upsert(
            conn,
            "SELECT area_type_id FROM area_types WHERE area_type = ?",
            (name,),
            "INSERT INTO area_types (area_type) VALUES (?)",
            (name,),
        )

    areas = [
        ("Stockholm Central", "Urban", "Stockholm", "Sweden", "111 20"),
        ("Gothenburg Harbor", "Industrial", "Vastra Gotaland", "Sweden", "411 04"),
        ("Uppsala North", "Rural", "Uppsala", "Sweden", "752 63"),
    ]
    area_ids = {}
    for name, area_type, region, country, postal_code in areas:
        area_ids[name] = upsert(
            conn,
            "SELECT area_id FROM area WHERE area_name = ?",
            (name,),
            "INSERT INTO area (area_name, area_type_id, region, country, postal_code) VALUES (?, ?, ?, ?, ?)",
            (name, area_type_ids[area_type], region, country, postal_code),
        )

    team_ids = {}
    for name, area_ref in [("Blue Falcons", "Stockholm Central"), ("Crimson Builders", "Gothenburg Harbor"), ("Northwind Crew", "Uppsala North")]:
        team_ids[name] = upsert(
            conn,
            "SELECT team_id FROM team WHERE team_name = ?",
            (name,),
            "INSERT INTO team (team_name, area_id) VALUES (?, ?)",
            (name, area_ids[area_ref]),
        )

    role_ids = {}
    for name, desc in [("Admin", "System administrator"), ("Project Manager", "Runs projects"), ("Viewer", "Read-only access")]:
        role_ids[name] = upsert(
            conn,
            "SELECT role_id FROM role WHERE role_name = ?",
            (name,),
            "INSERT INTO role (role_name, role_description) VALUES (?, ?)",
            (name, desc),
        )

    calendar_type_ids = {}
    for name, desc in [("Milestone", "Key project milestones"), ("General", "General calendar entries")]:
        calendar_type_ids[name] = upsert(
            conn,
            "SELECT type_id FROM calendar_types WHERE type_name = ?",
            (name,),
            "INSERT INTO calendar_types (type_name, type_description) VALUES (?, ?)",
            (name, desc),
        )

    color_ids = {}
    for name, hex_value, category in [
        ("Sky Blue", "#4aa3ff", "Status"),
        ("Sunset Orange", "#ff784a", "Status"),
        ("Forest Green", "#4caf50", "Status"),
    ]:
        color_ids[name] = upsert(
            conn,
            "SELECT color_id FROM color WHERE hex_value = ?",
            (hex_value,),
            "INSERT INTO color (name, hex_value, category) VALUES (?, ?, ?)",
            (name, hex_value, category),
        )

    status_ids = {}
    for name, priority in [("Planned", 1), ("In Progress", 2), ("Blocked", 3), ("Done", 4)]:
        status_ids[name] = upsert(
            conn,
            "SELECT status_id FROM project_status WHERE status_name = ?",
            (name,),
            "INSERT INTO project_status (status_name, status_priority) VALUES (?, ?)",
            (name, priority),
        )

    project_type_ids = {}
    for name, desc in [("Construction", "Construction project"), ("Service", "Service project"), ("Maintenance", "Maintenance project")]:
        project_type_ids[name] = upsert(
            conn,
            "SELECT type_id FROM project_type WHERE type_name = ?",
            (name,),
            "INSERT INTO project_type (type_name, type_description) VALUES (?, ?)",
            (name, desc),
        )

    priority_ids = {}
    for name in ["Low", "Medium", "High"]:
        priority_ids[name] = upsert(
            conn,
            "SELECT priority_id FROM priority_list WHERE priority_name = ?",
            (name,),
            "INSERT INTO priority_list (priority_name) VALUES (?)",
            (name,),
        )

    return {
        "area_ids": area_ids,
        "team_ids": team_ids,
        "role_ids": role_ids,
        "calendar_type_ids": calendar_type_ids,
        "color_ids": color_ids,
        "status_ids": status_ids,
        "project_type_ids": project_type_ids,
        "priority_ids": priority_ids,
    }


def seed_users(conn, team_ids, role_ids):
    pwd = bcrypt.hashpw(b"password123", bcrypt.gensalt()).decode("utf-8")
    users = [
        ("alice", "alice@example.com", "Blue Falcons", "Admin"),
        ("bob", "bob@example.com", "Crimson Builders", "Project Manager"),
        ("carol", "carol@example.com", "Northwind Crew", "Viewer"),
    ]

    user_ids = {}
    for username, email, team_name, role_name in users:
        existing = conn.execute("SELECT user_id FROM user WHERE username = ?", (username,)).fetchone()
        if existing:
            user_ids[username] = existing["user_id"]
            continue

        cur = conn.execute(
            "INSERT INTO user (username, email_address, password, team_id) VALUES (?, ?, ?, ?)",
            (username, email, pwd, team_ids[team_name]),
        )
        conn.commit()
        user_id = cur.lastrowid
        user_ids[username] = user_id

        role_id = role_ids.get(role_name)
        if role_id:
            conn.execute(
                "INSERT OR IGNORE INTO user_role_map (user_id, role_id) VALUES (?, ?)",
                (user_id, role_id),
            )
            conn.commit()

    return user_ids


def seed_calendars(conn, calendar_type_ids):
    calendars = [
        (datetime.utcnow().date(), None, datetime.utcnow().date() + timedelta(days=30), "Milestone"),
        (datetime.utcnow().date(), None, datetime.utcnow().date() + timedelta(days=60), "General"),
    ]
    calendar_ids = []
    for create_date, update_date, cal_date, type_name in calendars:
        cur = conn.execute(
            "INSERT INTO calendar (create_date, update_date, calendar_date, type_id) VALUES (?, ?, ?, ?)",
            (create_date, update_date, cal_date, calendar_type_ids[type_name]),
        )
        conn.commit()
        calendar_ids.append(cur.lastrowid)
    return calendar_ids


def seed_projects(conn, lookups, user_ids, calendar_ids):
    projects = [
        {
            "name": "Central Station Upgrade",
            "description": "Modernize the central station with new platforms and signage.",
            "color": "Sky Blue",
            "team": "Blue Falcons",
            "owner": "alice",
            "status": "In Progress",
            "type": "Construction",
            "priority": "High",
            "location": "Stockholm Central",
            "calendar_idx": 0,
        },
        {
            "name": "Harbor Crane Service",
            "description": "Quarterly service of dockside cranes and safety checks.",
            "color": "Sunset Orange",
            "team": "Crimson Builders",
            "owner": "bob",
            "status": "Planned",
            "type": "Service",
            "priority": "Medium",
            "location": "Gothenburg Harbor",
            "calendar_idx": 1,
        },
        {
            "name": "Northwind Bridge Inspection",
            "description": "Routine inspection of the Northwind overpass structure.",
            "color": "Forest Green",
            "team": "Northwind Crew",
            "owner": "carol",
            "status": "Planned",
            "type": "Maintenance",
            "priority": "Low",
            "location": "Uppsala North",
            "calendar_idx": 1,
        },
    ]

    for proj in projects:
        exists = conn.execute("SELECT project_id FROM project WHERE project = ?", (proj["name"],)).fetchone()
        if exists:
            continue

        conn.execute(
            """
            INSERT INTO project (
                project, description, create_date, update_date, updated_by, calendar_id, color_id, user_id,
                team_id, current_status_id, user_role_id, type_id, location_id, priority_id
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                proj["name"],
                proj["description"],
                datetime.utcnow(),
                None,
                proj["owner"],
                calendar_ids[proj["calendar_idx"]],
                lookups["color_ids"][proj["color"]],
                user_ids[proj["owner"]],
                lookups["team_ids"][proj["team"]],
                lookups["status_ids"][proj["status"]],
                lookups["role_ids"]["Project Manager"],
                lookups["project_type_ids"][proj["type"]],
                lookups["area_ids"][proj["location"]],
                lookups["priority_ids"][proj["priority"]],
            ),
        )
        conn.commit()


def main():
    conn = connect()
    lookups = seed_lookup_tables(conn)
    user_ids = seed_users(conn, lookups["team_ids"], lookups["role_ids"])
    calendar_ids = seed_calendars(conn, lookups["calendar_type_ids"])
    seed_projects(conn, lookups, user_ids, calendar_ids)

    print("Seed completed. Users:", list(user_ids.keys()))


if __name__ == "__main__":
    main()
