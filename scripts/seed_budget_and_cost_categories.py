"""
Seed both budget_category and cost_category with construction categories.

- budget_category: high-level entreprenad rubrics (used for budget/cost-estimate grouping)
- cost_category: more detailed breakdown (can be used for finer cost allocation later)

Run:
    python scripts/seed_budget_and_cost_categories.py
"""

import sqlite3
from pathlib import Path

from app.config import DB_FILE  # type: ignore

BUDGET_CATEGORIES = [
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

# More detailed cost categories for finer breakdowns (budget_category_key links to budget_category.name)
COST_CATEGORIES = [
    ("Förstudie/Geoteknik", "Geotekniska undersökningar, miljöprovtagning", "Projektering"),
    ("Projektering - Arkitekt", "Programhandling, systemhandling, bygghandling", "Projektering"),
    ("Projektering - Konstruktion", "Bärverk, grundläggning, stål/betong", "Projektering"),
    ("Projektering - Installation", "VVS, El/Tele, styr, brand", "Projektering"),
    ("Projektering - Brand", "Brandskyddsdokumentation, utrymning, brandteknik", "Projektering"),
    ("Projektering - Akustik", "Akustikberäkningar och ljudkrav", "Projektering"),
    ("Mark - Schakt/Fyll", "Schakt, fyllning, återfyllning, transporter", "Mark & Grund"),
    ("Mark - Grundläggning", "Pålning, plintar, kantbalkar, källargolv", "Mark & Grund"),
    ("Mark - VA/Drän", "Dagvatten, spillvatten, dränering", "Mark & Grund"),
    ("Mark - Gata/Väg", "Vägar, infarter, kantsten, skyltning", "Mark & Grund"),
    ("Mark - Mätning/Utsättning", "Mätning, utsättning, inmätning", "Mark & Grund"),
    ("Stomme - Betong", "Platsgjutet, prefab, bjälklag, väggar", "Stomme"),
    ("Stomme - Stål", "Bärande stål, montage", "Stomme"),
    ("Stomme - Trä", "Regelstomme, limträ, KL-trä", "Stomme"),
    ("Stomme - Stabilisering", "Vindförband, stag, balkonginfästningar", "Stomme"),
    ("Tak", "Takstolar/balkar, underlagstak, tätskikt, plåt", "Yttertak & Tätt hus"),
    ("Fasad", "Yttervägg, puts, skivor, tegel, isolering, tätning", "Yttertak & Tätt hus"),
    ("Fasad - Plåt", "Bandtäckning, fasadplåt, beslag", "Yttertak & Tätt hus"),
    ("Fasad - Puts", "Putsade ytor, armering, grundning", "Yttertak & Tätt hus"),
    ("Fasad - Tegel", "Tegel, murverk, förband, konsoler", "Yttertak & Tätt hus"),
    ("Fönster/Glas", "Fönster, glaspartier, solskydd", "Fönster & Dörrar"),
    ("Ytterdörrar/Portar", "Entrépartier, portar, dörrar", "Fönster & Dörrar"),
    ("Innerväggar", "Regelväggar, skivor, isolering, glaspartier", "Invändiga ytskikt"),
    ("Invändiga ytskikt", "Golv, vägg, tak, målning, kakel/klinker", "Invändiga ytskikt"),
    ("Invändiga ytskikt - Golv", "Massiva golv, textil, plast, parkett", "Invändiga ytskikt"),
    ("Invändiga ytskikt - Vägg", "Målning, våtrum, panel, akustik", "Invändiga ytskikt"),
    ("Invändiga ytskikt - Tak", "Undertak, akustiktak, målning", "Invändiga ytskikt"),
    ("Snickerier", "Invändiga dörrar, lister, socklar, snickerier", "Invändiga ytskikt"),
    ("VVS - Rör", "Tappvatten, avlopp, radiatorer", "VVS"),
    ("VVS - Ventilation", "Kanaler, aggregat, don, styr", "VVS"),
    ("VVS - Kyla/Värme", "Kylmaskin, värmepump, fjärrvärme/kyla", "VVS"),
    ("VVS - Sprinkler", "Sprinklerinstallationer och provning", "VVS"),
    ("El - Kraft/Belysning", "Elinstallation, centraler, belysning", "El & Tele"),
    ("El - Svagström", "Data/tele, brandlarm, passage, larm", "El & Tele"),
    ("El - KNX/Smarta system", "Smarta styrsystem och integration", "El & Tele"),
    ("El - Blixtskydd", "Blixtskydd och jordning", "El & Tele"),
    ("Styr/Regler", "Automation, DUC, överordnat system", "Styr & Regler"),
    ("Hissar/Transport", "Hissar, rulltrappor", "Hissar & Transport"),
    ("Fast inredning", "Kök, garderober, fasta möbler", "Fast inredning"),
    ("Utemiljö", "Marksten, asfalt, planteringar, belysning ute", "Utemiljö"),
    ("Utemiljö - Lek/Trädgård", "Lekutrustning, planteringar, bevattning", "Utemiljö"),
    ("Utemiljö - Staket/Skärmar", "Staket, bullerskärmar, räcken", "Utemiljö"),
    ("Etablering", "Bodar, ställning, kranar, temporär el/vatten", "Tillfälliga arbeten"),
    ("Etablering - Skydd/Miljö", "Skydd av träd, dammhantering, miljöskydd", "Tillfälliga arbeten"),
    ("Byggledning/Admin", "Platsledning, kontroll, arbetsmiljö, administration", "Byggledning & Administration"),
    ("Byggledning - Kontroll/Besiktning", "Egenkontroller, besiktningar, provningar", "Byggledning & Administration"),
    ("Byggledning - Drift/Överlämning", "Driftinstruktioner, utbildning, överlämning", "Byggledning & Administration"),
    ("Risk/Oförutsett", "Reserv för risk och oförutsedda kostnader", "Oförutsett"),
    # Extra granular items
    ("Mark - Spont/Schaktstöd", "Spont, släntstöd, avstängningar", "Mark & Grund"),
    ("Mark - Bergsprängning", "Sprängning, bergschakt, bergförstärkning", "Mark & Grund"),
    ("Mark - Radon/Markmiljö", "Radonskydd, markrening", "Mark & Grund"),
    ("Tak - Taksäkerhet", "Taksäkerhetsanordningar, gångbryggor, stegar", "Yttertak & Tätt hus"),
    ("Tak - Solceller/Förberedelse", "Solcellsförberedelse eller installation", "Yttertak & Tätt hus"),
    ("Fasad - Fönsterbleck/Plåt", "Fönsterbleck, anslutningsplåt, beslag", "Fönster & Dörrar"),
    ("Fönster - Solskydd/Insekts", "Solskydd, persienner, insektsnät", "Fönster & Dörrar"),
    ("Invändigt - Brandskydd", "Brandtätningar, brandtäckning, brandcellsindelning", "Invändiga ytskikt"),
    ("Invändigt - Akustik", "Akustikpaneler, ljudabsorbenter", "Invändiga ytskikt"),
    ("Invändigt - Våtrum", "Tätskikt, vägg/golv i våtrum", "Invändiga ytskikt"),
    ("Snickerier - Special", "Specialsnickerier, receptionsdisk, fast möbel", "Invändiga ytskikt"),
    ("VVS - Mät/Regler", "Mätare, ventiler, reglerutrustning VVS", "VVS"),
    ("VVS - Sanitet", "Sanitetsporslin, blandare, duschväggar", "VVS"),
    ("El - Reservkraft/UPS", "Reservkraft, UPS, nödströmsuttag", "El & Tele"),
    ("El - Laddinfrastruktur", "Laddinfrastruktur för fordon", "El & Tele"),
    ("El - Belysningsstyrning", "Närvarostyrning, ljusreglering", "El & Tele"),
    ("Styr - Integration", "Integration mot BMS/SCADA", "Styr & Regler"),
    ("Styr - Mätning/Energi", "Energimätning, undermätning", "Styr & Regler"),
    ("Hiss - Tillval", "Kabinutförande, specialpaneler, access", "Hissar & Transport"),
    ("Inredning - Maskiner", "Vitvaror, köksmaskiner, diskmaskiner", "Fast inredning"),
    ("Inredning - Förvaring", "Skåpsinredningar, förrådssystem", "Fast inredning"),
    ("Utemiljö - VA/Dagvatten", "Dagvattenmagasin, drän, oljeavskiljare", "Utemiljö"),
    ("Utemiljö - Belysning", "Yttre belysning, stolpar, armaturer", "Utemiljö"),
    ("Etablering - Trafik/Logistik", "Trafikanordningsplan, logistikkostnader", "Tillfälliga arbeten"),
    ("Etablering - Avfall/Återbruk", "Container, sortering, återbrukshantering", "Tillfälliga arbeten"),
    ("Oförutsett - Riskreserv", "Specifik riskreservposter", "Oförutsett"),
]


def ensure_cost_category_schema(conn: sqlite3.Connection):
    # add budget_category_key column if missing
    cols = {r[1] for r in conn.execute("PRAGMA table_info(cost_category)").fetchall()}
    if "budget_category_key" not in cols:
        conn.execute("ALTER TABLE cost_category ADD COLUMN budget_category_key TEXT")
        conn.commit()


def upsert_budget_categories(conn: sqlite3.Connection):
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS budget_category (
            category_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            description TEXT
        )
        """
    )
    existing = {row[0] for row in conn.execute("SELECT name FROM budget_category").fetchall()}
    to_insert = [c for c in BUDGET_CATEGORIES if c[0] not in existing]
    if to_insert:
        conn.executemany(
            "INSERT INTO budget_category (name, description) VALUES (?, ?)", to_insert
        )
    return len(to_insert)


def upsert_cost_categories(conn: sqlite3.Connection):
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS cost_category (
            category_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            description TEXT,
            budget_category_key TEXT
        )
        """
    )
    ensure_cost_category_schema(conn)
    existing = {row[0] for row in conn.execute("SELECT name FROM cost_category").fetchall()}
    to_insert = [c for c in COST_CATEGORIES if c[0] not in existing]
    if to_insert:
        conn.executemany(
            "INSERT INTO cost_category (name, description, budget_category_key) VALUES (?, ?, ?)",
            to_insert,
        )
    # backfill keys for any existing rows missing the link
    for name, _, key in COST_CATEGORIES:
        conn.execute(
            "UPDATE cost_category SET budget_category_key=? WHERE name=? AND (budget_category_key IS NULL OR budget_category_key='')",
            (key, name),
        )
    return len(to_insert)


def main():
    db_path = Path(DB_FILE)
    if not db_path.exists():
        raise SystemExit(f"Database not found at {db_path}")

    conn = sqlite3.connect(db_path, timeout=15)
    conn.execute("PRAGMA busy_timeout=15000")
    try:
        n_budget = upsert_budget_categories(conn)
        n_cost = upsert_cost_categories(conn)
        conn.commit()
        print(f"Inserted {n_budget} budget categories, {n_cost} cost categories.")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
