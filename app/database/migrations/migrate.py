import json
import sqlite3
from pathlib import Path
from config import DB_FILE

BASE_DIR = Path(__file__).resolve().parent
MIGRATIONS_DIR = BASE_DIR
VERSION_DIR = BASE_DIR / "version"
VERSION_FILE = VERSION_DIR / "version.json"


def get_current_version() -> int:
    """Read current migration version from file, defaulting to 0."""
    VERSION_DIR.mkdir(parents=True, exist_ok=True)
    if not VERSION_FILE.exists():
        VERSION_FILE.write_text('{"version": 0}\n', encoding="utf-8")

    with VERSION_FILE.open("r", encoding="utf-8") as f:
        return json.load(f).get("version", 0)


def update_version(version: int):
    """Persist the migration version to disk."""
    with VERSION_FILE.open("w", encoding="utf-8") as f:
        json.dump({"version": version}, f, indent=4)


def run_migrations(db_path: str = DB_FILE):
    """
    Apply pending SQL migrations in MIGRATIONS_DIR against the SQLite DB.
    Migration files must be named with a leading integer prefix, e.g. 0001_init.sql.
    """
    current_version = get_current_version()
    print(f"Current database version: {current_version}")

    migrations = sorted(MIGRATIONS_DIR.glob("*.sql"))
    new_version = current_version

    with sqlite3.connect(db_path) as conn:
        cursor = conn.cursor()

        for migration_file in migrations:
            try:
                migration_version = int(migration_file.stem.split("_")[0])
            except (ValueError, IndexError):
                print(f"Skipping invalid migration file name: {migration_file.name}")
                continue

            if migration_version > current_version:
                print(f"Applying migration {migration_file.name}...")
                sql_script = migration_file.read_text(encoding="utf-8")
                try:
                    cursor.executescript(sql_script)
                except sqlite3.OperationalError as exc:
                    msg = str(exc).lower()
                    # Allow idempotent-ish migrations when a column/table already exists in an environment
                    # where schema guards ran ahead of migrations.
                    if "duplicate column name" in msg:
                        print(f"Migration {migration_file.name} skipped duplicate column: {exc}")
                    else:
                        raise
                new_version = migration_version

        conn.commit()

    if new_version > current_version:
        update_version(new_version)
        print(f"Database migrated to version {new_version}.")
    else:
        print("Database is already up to date.")
