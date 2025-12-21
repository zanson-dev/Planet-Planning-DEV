"""
Generate service and view stubs from the existing SQLite schema.
Services wrap the generated DAOs; views expose basic JSON CRUD endpoints.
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
    # PRAGMA table_info returns: cid, name, type, notnull, dflt_value, pk
    return conn.execute(f"PRAGMA table_info('{table}')").fetchall()


def render_services(schema):
    # schema: list of tuples (table, columns)
    imports = ", ".join(f"{camel(t)}DAO" for t, _ in schema)
    lines = [f"from dao.generated_daos import {imports}", ""]

    for table, cols in schema:
        class_name = f"{camel(table)}Service"
        pk_cols = [c[1] for c in cols if c[5]]
        pk = pk_cols[0] if pk_cols else "id"
        non_pk = [c[1] for c in cols if c[1] not in pk_cols]

        def_args = ", ".join(f"{c}=None" for c in non_pk) or "*args"
        call_args = ", ".join(non_pk)
        update_args = ", ".join([f"{pk}"] + non_pk)
        update_call = ", ".join([pk] + non_pk)

        lines.append(f"class {class_name}:")
        lines.append("    def __init__(self, db):")
        lines.append(f"        self.dao = {camel(table)}DAO(db)")
        lines.append("")
        lines.append(f"    def get(self, {pk}):")
        lines.append(f"        return self.dao.get({pk})")
        lines.append("")
        lines.append("    def all(self):")
        lines.append("        return self.dao.all()")
        lines.append("")
        lines.append(f"    def create(self, {def_args}):")
        if non_pk:
            lines.append(f"        return self.dao.create({call_args})")
        else:
            lines.append("        return self.dao.create()")
        lines.append("")
        lines.append(f"    def update(self, {update_args}):")
        if non_pk:
            lines.append(f"        return self.dao.update({update_call})")
        else:
            lines.append(f"        return self.dao.update({pk})")
        lines.append("")
        lines.append(f"    def delete(self, {pk}):")
        lines.append(f"        return self.dao.delete({pk})")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def render_views(schema, url_prefix="/"):
    service_imports = ", ".join(f"{camel(t)}Service" for t, _ in schema)
    lines = [
        "from flask import Blueprint, request, jsonify, g",
        f"from services.generated_services import {service_imports}",
        "",
        "def row_to_dict(row):",
        "    try:",
        "        return dict(row)",
        "    except Exception:",
        "        return row",
        "",
    ]

    for table, cols in schema:
        bp_name = f"{table}_bp"
        class_name = f"{camel(table)}Service"
        pk_cols = [c[1] for c in cols if c[5]]
        pk = pk_cols[0] if pk_cols else "id"
        non_pk = [c[1] for c in cols if c[1] not in pk_cols]
        create_args = ", ".join(f"data.get('{c}')" for c in non_pk)
        update_args = ", ".join([f"{pk}"] + [f"data.get('{c}')" for c in non_pk])

        prefix = f"{url_prefix.rstrip('/')}/{table}".replace("//", "/")
        lines.append(f"{bp_name} = Blueprint('{table}', __name__, url_prefix='{prefix}')")
        lines.append("")
        lines.append(f"def svc_{table}():")
        lines.append(f"    return {class_name}(g.db)")
        lines.append("")
        lines.append(f"@{bp_name}.route('/', methods=['GET'])")
        lines.append(f"def list_{table}():")
        lines.append(f"    rows = svc_{table}().all()")
        lines.append("    return jsonify([row_to_dict(r) for r in rows])")
        lines.append("")
        lines.append(f"@{bp_name}.route('/<{ 'int:' + pk if pk.endswith('id') else pk}>', methods=['GET'])")
        lines.append(f"def get_{table}({pk}):")
        lines.append(f"    row = svc_{table}().get({pk})")
        lines.append("    if not row:")
        lines.append("        return jsonify({'error': 'not found'}), 404")
        lines.append("    return jsonify(row_to_dict(row))")
        lines.append("")
        lines.append(f"@{bp_name}.route('/', methods=['POST'])")
        lines.append(f"def create_{table}():")
        lines.append("    data = request.get_json() or {}")
        if non_pk:
            lines.append(f"    new_id = svc_{table}().create({create_args})")
        else:
            lines.append(f"    new_id = svc_{table}().create()")
        lines.append(f"    created = svc_{table}().get(new_id)")
        lines.append("    return jsonify(row_to_dict(created)), 201")
        lines.append("")
        lines.append(f"@{bp_name}.route('/<{ 'int:' + pk if pk.endswith('id') else pk}>', methods=['PUT', 'PATCH'])")
        lines.append(f"def update_{table}({pk}):")
        lines.append("    data = request.get_json() or {}")
        if non_pk:
            lines.append(f"    svc_{table}().update({update_args})")
        else:
            lines.append(f"    svc_{table}().update({pk})")
        lines.append(f"    updated = svc_{table}().get({pk})")
        lines.append("    return jsonify(row_to_dict(updated))")
        lines.append("")
        lines.append(f"@{bp_name}.route('/<{ 'int:' + pk if pk.endswith('id') else pk}>', methods=['DELETE'])")
        lines.append(f"def delete_{table}({pk}):")
        lines.append(f"    svc_{table}().delete({pk})")
        lines.append("    return jsonify({'deleted': True})")
        lines.append("")
    bp_names = [f"{t}_bp" for t, _ in schema]
    lines.append(f"GENERATED_BLUEPRINTS = [{', '.join(bp_names)}]")
    return "\n".join(lines).rstrip() + "\n"


def generate(db_path: str, services_out: Path, views_out: Path, url_prefix: str = "/"):
    db_file = Path(db_path)
    if not db_file.exists():
        raise SystemExit(f"DB file not found: {db_file}")

    with sqlite3.connect(db_file) as conn:
        conn.row_factory = sqlite3.Row
        tables = load_tables(conn)
        schema = [(t, load_columns(conn, t)) for t in tables]

    services_out.write_text(render_services(schema), encoding="utf-8")
    views_out.write_text(render_views(schema, url_prefix=url_prefix), encoding="utf-8")
    print(f"Wrote services to {services_out}")
    print(f"Wrote views to {views_out}")


def parse_args():
    parser = argparse.ArgumentParser(description="Generate service and view stubs from SQLite schema.")
    parser.add_argument("--db", default=DB_FILE, help="Path to SQLite DB (default: config.DB_FILE)")
    parser.add_argument("--services-out", default="app/services/generated_services.py", help="Output path for services file")
    parser.add_argument("--views-out", default="app/views/generated_views.py", help="Output path for views file")
    parser.add_argument("--prefix", default="/api", help="URL prefix for generated blueprints (default: /api)")
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    if not args.db:
        raise SystemExit("Could not import DB_FILE from config.py. Please pass --db.")
    generate(args.db, Path(args.services_out), Path(args.views_out), url_prefix=args.prefix)
