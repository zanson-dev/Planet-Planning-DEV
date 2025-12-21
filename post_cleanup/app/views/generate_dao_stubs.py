"""
Utility to generate DAO skeletons from an existing SQLite database.
Reads table/column metadata and prints Python class stubs you can copy
into app/dao and app/services, or write to a file with --out.
"""
import argparse
from pathlib import Path
import sqlite3

try:
    from config import DB_FILE
except Exception:
    DB_FILE = None


def camel(name: str) -> str:
    parts = [part for part in name.replace("-", "_").split("_") if part]
    return "".join(part.capitalize() for part in parts)


def load_tables(conn):
    rows = conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name"
    ).fetchall()
    return [row[0] for row in rows]


def load_columns(conn, table: str):
    return conn.execute(f"PRAGMA table_info('{table}')").fetchall()


def stub_for_table(table: str, columns):
    pk_cols = [col[1] for col in columns if col[5]]  # pk flag is index 5
    non_pk = [col[1] for col in columns if col[1] not in pk_cols]

    class_name = f"{camel(table)}DAO"
    pk_arg = pk_cols[0] if pk_cols else "id"
    params = ", ".join(non_pk)
    placeholders = ", ".join("?" for _ in non_pk) or "?"
    update_assignments = ", ".join(f"{c}=?" for c in non_pk)

    params_tuple = "(" + ", ".join(non_pk) + ("," if len(non_pk) == 1 else "") + ")"
    update_tuple = "(" + ", ".join(non_pk + [pk_arg]) + ("," if len(non_pk + [pk_arg]) == 1 else "") + ")"

    return f'''
class {class_name}:
    def __init__(self, db):
        self.db = db

    def get(self, {pk_arg}):
        return self.db.execute(
            "SELECT * FROM {table} WHERE {pk_arg}=?", ({pk_arg},)
        ).fetchone()

    def all(self):
        return self.db.execute(
            "SELECT * FROM {table}"
        ).fetchall()

    def create(self, {params}):
        cur = self.db.cursor()
        cur.execute(
            "INSERT INTO {table} ({params}) VALUES ({placeholders})",
            {params_tuple}
        )
        self.db.commit()
        return cur.lastrowid

    def update(self, {pk_arg}, {params}):
        self.db.execute(
            "UPDATE {table} SET {update_assignments} WHERE {pk_arg}=?",
            {update_tuple}
        )
        self.db.commit()

    def delete(self, {pk_arg}):
        self.db.execute(
            "DELETE FROM {table} WHERE {pk_arg}=?",
            ({pk_arg},)
        )
        self.db.commit()
'''.strip()


def main(db_path: str):
    db_file = Path(db_path)
    if not db_file.exists():
        raise SystemExit(f"DB file not found: {db_file}")

    with sqlite3.connect(db_file) as conn:
        conn.row_factory = sqlite3.Row
        tables = load_tables(conn)

        print("# DAO stubs generated from", db_file)
        for table in tables:
            cols = load_columns(conn, table)
            if not cols:
                continue
            print()
            print(stub_for_table(table, cols))

        print("\n# Services (manual wiring example)")
        for table in tables:
            class_name = f"{camel(table)}Service"
            dao_class = f"{camel(table)}DAO"
            print(f"\nclass {class_name}:\n    def __init__(self, db):\n        self.dao = {dao_class}(db)")


def parse_args():
    parser = argparse.ArgumentParser(description="Generate DAO stubs from an SQLite database.")
    parser.add_argument("--db", default=DB_FILE, help="Path to SQLite DB (default: config.DB_FILE)")
    parser.add_argument("--out", help="Optional output file to write stubs instead of printing.")
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    if not args.db:
        raise SystemExit("Could not import DB_FILE from config.py. Please pass --db.")

    content = []
    # Capture printed output into a list then optionally write to file.
    from io import StringIO
    import sys

    buffer = StringIO()
    # Temporarily redirect stdout
    old_stdout = sys.stdout
    sys.stdout = buffer
    try:
        main(args.db)
    finally:
        sys.stdout = old_stdout

    output = buffer.getvalue()
    if args.out:
        Path(args.out).write_text(output, encoding="utf-8")
        print(f"Wrote stubs to {args.out}")
    else:
        print(output)
