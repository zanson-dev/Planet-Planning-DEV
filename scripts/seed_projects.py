"""
Seed the local SQLite database with a handful of test construction projects.

Usage:
    python scripts/seed_projects.py

If the database is currently locked (e.g. dev server running a write),
stop the server first and rerun this script.
"""

import sqlite3
from pathlib import Path

# Reuse the configured database file
from app.config import DB_FILE  # type: ignore


PROJECTS = [
    ("Stomresning Kontorshus", "Bygger stomme för nytt 5‑vånings kontorshus i city."),
    ("Renovering Bad/Tvättstuga", "Totalrenovering av badrum och tvättstuga i villa."),
    ("Nybyggnad Radhusområde", "12 nya radhus med gemensamhetsytor och carport."),
    ("Industrilager Tillbyggnad", "Utökning av befintligt lager med 1500 kvm platta."),
    ("Skolrenovering Etapp 1", "Upprustning av klassrum, ventilation och fasad."),
]


def main() -> None:
    db_path = Path(DB_FILE)
    if not db_path.exists():
        raise SystemExit(f"Database not found at {db_path}")

    conn = sqlite3.connect(db_path, timeout=10)
    conn.execute("PRAGMA busy_timeout=10000")
    try:
        # avoid inserting duplicates by name
        existing = {
            row[0] for row in conn.execute("SELECT project FROM project").fetchall()
        }
        to_insert = [p for p in PROJECTS if p[0] not in existing]
        if not to_insert:
            print("No new projects to insert; all test names already exist.")
            return

        conn.executemany(
            "INSERT INTO project (project, description) VALUES (?, ?)", to_insert
        )
        conn.commit()
        print(f"Inserted {len(to_insert)} projects.")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
