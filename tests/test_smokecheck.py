from __future__ import annotations

import importlib.util
from pathlib import Path
import sys
import sqlite3


REPO_ROOT = Path(__file__).resolve().parents[1]
SMOKECHECK_PATH = REPO_ROOT / "scripts" / "smokecheck.py"


def _load_smokecheck_module():
    spec = importlib.util.spec_from_file_location("smokecheck_module", SMOKECHECK_PATH)
    module = importlib.util.module_from_spec(spec)
    assert spec is not None
    assert spec.loader is not None
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def test_smokecheck_warning_summary_formats_components():
    module = _load_smokecheck_module()
    runner = module.Smokecheck()
    runner.health_payload = {
        "warnings": [
            {"component": "startup", "detail": "startup degraded"},
            {"component": "runtime", "detail": "runtime degraded"},
            {"component": "runtime", "detail": "secondary runtime detail"},
            {"component": "navigation_cache", "detail": "navigation reload failed"},
        ],
        "summary": {"warning_count": 4},
    }

    assert (
        runner.format_warning_summary()
        == "Warnings: 4 health warning(s) across 3 component(s): navigation_cache [high] (1): navigation reload failed; startup [low] (1): startup degraded; runtime [low] (2): runtime degraded"
    )


def test_smokecheck_run_prints_warning_summary(capsys):
    module = _load_smokecheck_module()
    runner = module.Smokecheck()
    runner.check_repo_layout = lambda: "core repo files exist"
    runner.check_python_runtime = lambda: "python ok"
    runner.check_dependencies = lambda: "deps ok"
    runner.check_pytest_available = lambda: "pytest ok"
    runner.check_database = lambda: "db ok"
    runner.check_create_app = lambda: "app ok"
    runner.check_routes = lambda: "routes ok"

    def _check_health_endpoint():
        runner.health_payload = {
            "warnings": [{"component": "runtime", "detail": "degraded"}],
            "summary": {"warning_count": 1},
        }
        return "health endpoint green with 1 warning(s)"

    runner.check_health_endpoint = _check_health_endpoint

    exit_code = runner.run()
    captured = capsys.readouterr()

    assert exit_code == 0
    assert "Warnings: 1 health warning(s) across 1 component(s): runtime [low] (1): degraded" in captured.out
    assert "Summary: 8/8 checks passed" in captured.out


def test_smokecheck_database_check_retries_operational_error(monkeypatch):
    module = _load_smokecheck_module()
    runner = module.Smokecheck()
    attempts = {"count": 0}

    class _Connection:
        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc, tb):
            return False

        def execute(self, _sql):
            class _Cursor:
                def fetchall(self):
                    return [
                        ("user",),
                        ("project",),
                        ("projects",),
                        ("hr_employee",),
                        ("dashboards",),
                        ("outgoing_invoice",),
                    ]

            return _Cursor()

    def _connect(_path):
        attempts["count"] += 1
        if attempts["count"] < 3:
            raise sqlite3.OperationalError("disk I/O error")
        return _Connection()

    monkeypatch.setattr(module.sqlite3, "connect", _connect)
    monkeypatch.setattr(module.time, "sleep", lambda _seconds: None)

    detail = runner.check_database()

    assert detail == "database reachable with 6 tables"
    assert attempts["count"] == 3


def test_smokecheck_formats_disk_io_error_with_hint():
    module = _load_smokecheck_module()
    runner = module.Smokecheck()

    detail = runner.format_exception_detail(
        "database",
        sqlite3.OperationalError("disk I/O error"),
    )

    assert "OperationalError: disk I/O error" in detail
    assert "bash App.sh --list" in detail
    assert "bash App.sh --stop" in detail
