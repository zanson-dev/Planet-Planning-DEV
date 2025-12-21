"""
Drop item_name, unit, and quantity from budget_item table.

SQLite does not support DROP COLUMN directly, so we recreate the table.
Run:
    python scripts/migrate_drop_budget_item_cols.py
"""

import sqlite3
from pathlib import Path

from app.config import DB_FILE  # type: ignore


def migrate():
    db_path = Path(DB_FILE)
    conn = sqlite3.connect(db_path, timeout=15)
    conn.execute("PRAGMA busy_timeout=15000")
    cur = conn.cursor()

    cur.execute("PRAGMA foreign_keys=OFF;")
    conn.commit()

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS budget_item_new (
            budget_item_id INTEGER PRIMARY KEY AUTOINCREMENT,
            budget_id INTEGER NOT NULL,
            description TEXT,
            unit_cost REAL,
            line_total REAL,
            budget_category_id INTEGER
        )
        """
    )
    # copy existing data, collapsing line_total to unit_cost when missing
    cur.execute(
        """
        INSERT INTO budget_item_new (budget_id, description, unit_cost, line_total, budget_category_id)
        SELECT budget_id,
               description,
               unit_cost,
               COALESCE(line_total, unit_cost),
               budget_category_id
        FROM budget_item
        """
    )
    conn.commit()

    cur.execute("ALTER TABLE budget_item RENAME TO budget_item_old;")
    cur.execute("ALTER TABLE budget_item_new RENAME TO budget_item;")
    conn.commit()

    # clean up
    cur.execute("DROP TABLE budget_item_old;")
    conn.commit()
    cur.execute("PRAGMA foreign_keys=ON;")
    conn.commit()
    conn.close()
    print("Migration complete: removed item_name, unit, quantity from budget_item.")


if __name__ == "__main__":
    migrate()
