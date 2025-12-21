import os
from pathlib import Path
from config import DB_FILE
from database.migrationcontroller import is_migration_on


def init_database(db_path: str = DB_FILE):
    """
    Ensure the SQLite database file exists and apply migrations.
    """
    db_file = Path(db_path)
    db_file.parent.mkdir(parents=True, exist_ok=True)

    if not db_file.exists():
        db_file.touch()
        run_mig = 1
    else:
        # Even if it exists, allow running migrations.
        run_mig = 1

    is_migration_on(str(db_file), run_mig)
