#!/usr/bin/env python3
from pathlib import Path
import sqlite3

# Point this to your DB file
DB_PATH = Path(__file__).resolve().parent / "database" / "planet_planner.sqlite"

def list_tables(db_path: Path, include_internal: bool = False):
    sql = """
        SELECT name
        FROM sqlite_master
        WHERE type = 'table'
    """
    if not include_internal:
        sql += " AND name NOT LIKE 'sqlite_%'"
    sql += " ORDER BY name"

    with sqlite3.connect(db_path) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(sql).fetchall()
        return [row["name"] if "name" in row.keys() else row[0] for row in rows]

if __name__ == "__main__":
    tables = list_tables(DB_PATH, include_internal=False)
    print("\n".join(tables))
