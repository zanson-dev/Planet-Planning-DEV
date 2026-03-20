#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sqlite3
import sys
from datetime import datetime, timezone
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
APP_DIR = REPO_ROOT / "app"
repo_root_str = str(REPO_ROOT)
app_dir_str = str(APP_DIR)
for path in (repo_root_str, app_dir_str):
    if path in sys.path:
        sys.path.remove(path)
sys.path.insert(0, repo_root_str)
sys.path.insert(1, app_dir_str)

from app.config import DB_FILE
from app.database.iData import init_database


DB_PATH = Path(DB_FILE)
BACKUP_DIR = DB_PATH.parent / "backups"


def utc_timestamp() -> str:
    return datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def db_sidecars(db_path: Path) -> list[Path]:
    return [
        db_path,
        Path(f"{db_path}-wal"),
        Path(f"{db_path}-shm"),
    ]


def probe_database(db_path: Path) -> dict[str, object]:
    info: dict[str, object] = {
        "db_path": str(db_path),
        "exists": db_path.exists(),
        "readable": False,
        "table_count": 0,
        "error": "",
    }
    if db_path.exists():
        info["size_bytes"] = db_path.stat().st_size
    try:
        with sqlite3.connect(db_path) as conn:
            row = conn.execute("SELECT COUNT(*) FROM sqlite_master WHERE type='table'").fetchone()
            info["table_count"] = int(row[0]) if row else 0
            info["readable"] = True
    except Exception as exc:
        info["error"] = f"{type(exc).__name__}: {exc}"
    return info


def backup_database(db_path: Path) -> list[Path]:
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    stamp = utc_timestamp()
    backups: list[Path] = []
    for original in db_sidecars(db_path):
        if not original.exists():
            continue
        target = BACKUP_DIR / f"{original.name}.{stamp}.bak"
        original.replace(target)
        backups.append(target)
    return backups


def rebuild_database(db_path: Path) -> dict[str, object]:
    backups = backup_database(db_path)
    init_database(str(db_path), run_migrations=True)
    result = probe_database(db_path)
    result["backups"] = [str(path) for path in backups]
    return result


def status_command() -> int:
    print(json.dumps(probe_database(DB_PATH), ensure_ascii=True, indent=2))
    return 0


def rebuild_command(force: bool) -> int:
    if not force:
        print("Refusing to rebuild without --yes.", file=sys.stderr)
        return 2
    result = rebuild_database(DB_PATH)
    print(json.dumps(result, ensure_ascii=True, indent=2))
    return 0 if result.get("readable") else 1


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Diagnose and rebuild the local SQLite database.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    subparsers.add_parser("status", help="Show current SQLite readability and table count.")

    rebuild_parser = subparsers.add_parser(
        "rebuild",
        help="Back up the current SQLite files and rebuild the database from migrations.",
    )
    rebuild_parser.add_argument("--yes", action="store_true", help="Confirm destructive rebuild.")
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    if args.command == "status":
        return status_command()
    if args.command == "rebuild":
        return rebuild_command(force=bool(args.yes))
    parser.error(f"Unknown command: {args.command}")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
