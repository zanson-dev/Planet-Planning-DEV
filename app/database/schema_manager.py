import sqlite3, os

MIGRATIONS_DIR = "/app/database/migrations/"


def apply_migrations(dbFile):
    conn = sqlite3.connect(dbFile)
    applied = set()

    # Load applied migrations table
    conn.execute("""
        CREATE TABLE IF NOT EXISTS migrations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT UNIQUE
        )
    """)

    for file in sorted(os.listdir(MIGRATIONS_DIR)):
        if file.endswith(".sql"):
            sql = open(os.path.join(MIGRATIONS_DIR, file)).read()

            # Skip if migration already executed
            exists = conn.execute(
                "SELECT 1 FROM migrations WHERE filename = ?",
                (file,)
            ).fetchone()

            if exists:
                continue

            print(f"Applying migration {file}...")
            conn.executescript(sql)

            conn.execute(
                "INSERT INTO migrations (filename) VALUES (?)",
                (file,)
            )
            conn.commit()

    conn.close()