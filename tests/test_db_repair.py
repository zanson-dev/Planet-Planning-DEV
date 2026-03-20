from __future__ import annotations

import importlib.util
import sqlite3
import sys
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT_PATH = REPO_ROOT / "scripts" / "db_repair.py"


def _load_module():
    spec = importlib.util.spec_from_file_location("db_repair_module", SCRIPT_PATH)
    module = importlib.util.module_from_spec(spec)
    assert spec is not None
    assert spec.loader is not None
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def test_probe_database_reports_readable_database(tmp_path):
    module = _load_module()
    db_path = tmp_path / "sample.sqlite"
    with sqlite3.connect(db_path) as conn:
        conn.execute("CREATE TABLE sample(id INTEGER PRIMARY KEY)")

    info = module.probe_database(db_path)

    assert info["exists"] is True
    assert info["readable"] is True
    assert info["table_count"] == 1
    assert info["error"] == ""


def test_rebuild_database_moves_existing_files_and_recreates_db(tmp_path, monkeypatch):
    module = _load_module()
    db_path = tmp_path / "planet_planner.sqlite"
    wal_path = Path(f"{db_path}-wal")
    shm_path = Path(f"{db_path}-shm")
    db_path.write_text("broken", encoding="utf-8")
    wal_path.write_text("wal", encoding="utf-8")
    shm_path.write_text("shm", encoding="utf-8")

    monkeypatch.setattr(module, "BACKUP_DIR", tmp_path / "backups")

    def _init_database(path: str, run_migrations: bool = True):
        assert Path(path) == db_path
        assert run_migrations is True
        with sqlite3.connect(path) as conn:
            conn.execute("CREATE TABLE rebuilt(id INTEGER PRIMARY KEY)")

    monkeypatch.setattr(module, "init_database", _init_database)
    monkeypatch.setattr(module, "utc_timestamp", lambda: "20260320T000000Z")

    result = module.rebuild_database(db_path)

    assert result["readable"] is True
    assert result["table_count"] == 1
    assert len(result["backups"]) == 3
    assert not wal_path.exists()
    assert not shm_path.exists()
    assert db_path.exists()
