import argparse
import sqlite3

from config import DB_FILE
from services.dashboards_service import DashboardsService


def main():
    parser = argparse.ArgumentParser(description="Seed sample dashboards and widgets.")
    parser.add_argument("--user-id", type=int, default=1, help="Owner user_id to assign.")
    args = parser.parse_args()

    db = sqlite3.connect(DB_FILE, check_same_thread=False, timeout=5.0)
    db.row_factory = sqlite3.Row
    DashboardsService(db).seed_defaults(args.user_id)
    print("Seeded dashboards for user", args.user_id)


if __name__ == "__main__":
    main()
