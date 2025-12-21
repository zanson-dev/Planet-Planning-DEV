"""
Create a cost_category table (if missing) and seed common construction cost categories.

Run:
    python scripts/add_cost_categories.py
"""

import sqlite3
from pathlib import Path

from app.config import DB_FILE  # type: ignore

CATEGORIES = [
    ("Projektering", "Arkitekt, konstruktion, projektering och myndighetskontakter"),
    ("Mark & Grund", "Markarbete, sprängning, schakt, pålning, grundläggning"),
    ("Stomme", "Bärande stomme, prefabricerade element, platsgjuten betong, stål"),
    ("Yttertak & Tätt hus", "Takstolar, tätskikt, vattenavrinning, ytterväggar, fasad"),
    ("Fönster & Dörrar", "Ytter- och innerdörrar, fönster, portar, glaspartier"),
    ("Invändiga ytskikt", "Golv, vägg, tak, målning, kakel/klinker"),
    ("VVS", "VA, tappvatten, värme, ventilation, sanitet"),
    ("El & Tele", "Elinstallation, belysning, tele/data, brandlarm, passersystem"),
    ("Styr & Regler", "Styrsystem, automatik, övervakning"),
    ("Fast inredning", "Kök, garderober, fasta möbler, specialinredning"),
    ("Hissar & Transport", "Hissar, rulltrappor, interna transportlösningar"),
    ("Utemiljö", "Gårdsanläggning, planteringar, hårdgjorda ytor, belysning ute"),
    ("Tillfälliga arbeten", "Etablering, bodar, kranar, ställning, temporär el/vatten"),
    ("Byggledning & Administration", "Platsledning, byggmöten, kontroll, administration"),
    ("Oförutsett", "Reservpost för risk och oförutsedda kostnader"),
]


def ensure_table(conn: sqlite3.Connection) -> None:
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS cost_category (
            category_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            description TEXT
        )
        """
    )
    conn.commit()


def seed(conn: sqlite3.Connection) -> None:
    existing = {
        row[0]
        for row in conn.execute("SELECT name FROM cost_category").fetchall()
    }
    to_insert = [c for c in CATEGORIES if c[0] not in existing]
    if not to_insert:
        print("No new categories to insert; already seeded.")
        return
    conn.executemany(
        "INSERT INTO cost_category (name, description) VALUES (?, ?)", to_insert
    )
    conn.commit()
    print(f"Inserted {len(to_insert)} cost categories.")


def main() -> None:
    db_path = Path(DB_FILE)
    if not db_path.exists():
        raise SystemExit(f"Database not found at {db_path}")

    conn = sqlite3.connect(db_path, timeout=15)
    conn.execute("PRAGMA busy_timeout=15000")
    try:
        ensure_table(conn)
        seed(conn)
    finally:
        conn.close()


if __name__ == "__main__":
    main()
