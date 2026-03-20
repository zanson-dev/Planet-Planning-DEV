#!/usr/bin/env python3
"""Lightweight smoke test for the Kalkyl prototype baseline."""

from __future__ import annotations

import importlib
import json
import os
import sqlite3
import sys
import time
import traceback
from dataclasses import dataclass
from pathlib import Path
from typing import Callable


@dataclass
class CheckResult:
    name: str
    ok: bool
    detail: str


class Smokecheck:
    WARNING_COMPONENT_PRIORITY = {
        "database_lifecycle": 100,
        "navigation_cache": 90,
        "scaffold_navigation": 80,
        "scaffold_context": 70,
        "scaffold_badges": 60,
        "scaffold_user_settings": 50,
        "startup": 40,
        "runtime": 30,
        "unknown": 0,
    }
    SQLITE_RETRY_ATTEMPTS = 3
    SQLITE_RETRY_DELAY_SECONDS = 0.2

    def __init__(self) -> None:
        self.repo_root = Path(__file__).resolve().parents[1]
        self.results: list[CheckResult] = []
        self.app = None
        self.health_payload: dict | None = None

    def add(self, name: str, ok: bool, detail: str) -> None:
        self.results.append(CheckResult(name=name, ok=ok, detail=detail))

    def run_check(self, name: str, fn: Callable[[], str]) -> None:
        try:
            detail = fn()
        except Exception as exc:  # pragma: no cover - diagnostic path
            tb = self.format_exception_detail(name, exc)
            self.add(name, False, tb)
            return
        self.add(name, True, detail)

    def format_exception_detail(self, name: str, exc: Exception) -> str:
        tb = traceback.format_exception_only(type(exc), exc)[-1].strip()
        if (
            name == "database"
            and isinstance(exc, sqlite3.OperationalError)
            and "disk i/o error" in str(exc).lower()
        ):
            return (
                f"{tb} (check for stale local app processes with `bash App.sh --list` "
                "and stop them via `bash App.sh --stop`)"
            )
        return tb

    def check_repo_layout(self) -> str:
        required = [
            self.repo_root / "run.py",
            self.repo_root / "app" / "app.py",
            self.repo_root / "app" / "config.py",
            self.repo_root / "app" / "database" / "planet_planner.sqlite",
            self.repo_root / "app" / "config" / "navigation.yaml",
        ]
        missing = [str(path.relative_to(self.repo_root)) for path in required if not path.exists()]
        if missing:
            raise RuntimeError(f"missing required files: {', '.join(missing)}")
        return "core repo files exist"

    def check_python_runtime(self) -> str:
        version = sys.version_info
        if version < (3, 12):
            raise RuntimeError(f"Python 3.12+ required, found {sys.version.split()[0]}")
        return f"{sys.executable} ({sys.version.split()[0]})"

    def check_dependencies(self) -> str:
        modules = {
            "flask": "flask",
            "flask_socketio": "flask_socketio",
            "yaml": "PyYAML",
            "bcrypt": "bcrypt",
            "requests": "requests",
            "bs4": "beautifulsoup4",
        }
        missing = []
        for module_name, package_name in modules.items():
            try:
                importlib.import_module(module_name)
            except Exception:
                missing.append(package_name)
        if missing:
            raise RuntimeError(f"missing Python packages: {', '.join(missing)}")
        return "core runtime packages import correctly"

    def check_pytest_available(self) -> str:
        try:
            importlib.import_module("pytest")
        except Exception:
            raise RuntimeError("pytest is not installed in the current interpreter")
        return "pytest available"

    def check_database(self) -> str:
        db_path = self.repo_root / "app" / "database" / "planet_planner.sqlite"
        required_tables = {
            "user",
            "project",
            "projects",
            "hr_employee",
            "dashboards",
            "outgoing_invoice",
        }
        last_error = None
        for attempt in range(1, self.SQLITE_RETRY_ATTEMPTS + 1):
            try:
                with sqlite3.connect(db_path) as conn:
                    names = {
                        row[0]
                        for row in conn.execute(
                            "SELECT name FROM sqlite_master WHERE type='table'"
                        ).fetchall()
                    }
                break
            except sqlite3.OperationalError as exc:
                last_error = exc
                if attempt == self.SQLITE_RETRY_ATTEMPTS:
                    raise
                time.sleep(self.SQLITE_RETRY_DELAY_SECONDS * attempt)
        else:  # pragma: no cover - loop always breaks or raises
            raise RuntimeError(f"database check failed: {last_error}")
        missing = sorted(required_tables - names)
        if missing:
            raise RuntimeError(f"database missing core tables: {', '.join(missing)}")
        return f"database reachable with {len(names)} tables"

    def check_create_app(self) -> str:
        os.environ.setdefault("ALLOW_NON_VENV", "1")
        os.environ.setdefault("ENABLE_WORKERS", "0")
        os.environ.setdefault("ENABLE_LOGGING_INIT", "0")
        os.environ.setdefault("ENABLE_DB_MIGRATIONS", "0")
        if str(self.repo_root) not in sys.path:
            sys.path.insert(0, str(self.repo_root))
        app_module = importlib.import_module("app.app")
        app, _socketio = app_module.create_app()
        self.app = app
        return f"app created with {len(list(app.url_map.iter_rules()))} routes"

    def check_routes(self) -> str:
        if self.app is None:
            raise RuntimeError("app not initialized")

        client = self.app.test_client()
        expected = {
            "/auth/login": {200},
            "/config/navigation": {200},
            "/": {302},
            "/dashboard": {302},
        }
        observed: dict[str, int] = {}
        for path, allowed in expected.items():
            response = client.get(path)
            observed[path] = response.status_code
            if response.status_code not in allowed:
                raise RuntimeError(
                    f"{path} returned {response.status_code}, expected one of {sorted(allowed)}"
                )
        return json.dumps(observed, ensure_ascii=True)

    def check_health_endpoint(self) -> str:
        if self.app is None:
            raise RuntimeError("app not initialized")

        client = self.app.test_client()
        response = client.get("/__health.json")
        payload = response.get_json(silent=True) or {}
        self.health_payload = payload
        if response.status_code != 200:
            checks = payload.get("checks", {})
            raise RuntimeError(
                f"/__health.json returned {response.status_code} with checks={json.dumps(checks, ensure_ascii=True)}"
            )
        if not payload.get("ok"):
            raise RuntimeError(f"/__health.json returned ok=false: {json.dumps(payload, ensure_ascii=True)}")
        warnings = payload.get("warnings") or []
        summary = payload.get("summary") or {}
        if warnings:
            return (
                "health endpoint green with "
                f"{summary.get('warning_count', len(warnings))} warning(s): "
                f"{json.dumps(warnings, ensure_ascii=True)}"
            )
        return "health endpoint green"

    def format_warning_summary(self) -> str | None:
        payload = self.health_payload or {}
        warnings = payload.get("warnings") or []
        if not warnings:
            return None

        summary = payload.get("summary") or {}
        warning_count = summary.get("warning_count", len(warnings))
        component_summary: dict[str, dict[str, str | int]] = {}
        for warning in warnings:
            component = str(warning.get("component") or "unknown")
            detail = str(warning.get("detail") or "").strip()
            entry = component_summary.setdefault(
                component,
                {
                    "count": 0,
                    "detail": "",
                    "priority": self.WARNING_COMPONENT_PRIORITY.get(component, 10),
                },
            )
            entry["count"] = int(entry["count"]) + 1
            if detail and not entry["detail"]:
                entry["detail"] = detail

        ordered_components = sorted(
            component_summary.items(),
            key=lambda item: (-int(item[1]["priority"]), -int(item[1]["count"]), item[0]),
        )
        component_count = len(ordered_components)
        component_preview = "; ".join(
            (
                f"{component} [{self._warning_severity(component)}] ({entry['count']})"
                + (f": {entry['detail']}" if entry["detail"] else "")
            )
            for component, entry in ordered_components
        )
        return (
            f"Warnings: {warning_count} health warning(s) across "
            f"{component_count} component(s): {component_preview}"
        )

    def _warning_severity(self, component: str) -> str:
        priority = self.WARNING_COMPONENT_PRIORITY.get(component, 10)
        if priority >= 80:
            return "high"
        if priority >= 50:
            return "medium"
        return "low"

    def run(self) -> int:
        checks: list[tuple[str, Callable[[], str]]] = [
            ("repo-layout", self.check_repo_layout),
            ("python-runtime", self.check_python_runtime),
            ("dependencies", self.check_dependencies),
            ("pytest-available", self.check_pytest_available),
            ("database", self.check_database),
            ("create-app", self.check_create_app),
            ("routes", self.check_routes),
            ("health-endpoint", self.check_health_endpoint),
        ]
        for name, fn in checks:
            self.run_check(name, fn)

        failed = [result for result in self.results if not result.ok]
        for result in self.results:
            status = "PASS" if result.ok else "FAIL"
            print(f"[{status}] {result.name}: {result.detail}")

        print()
        warning_summary = self.format_warning_summary()
        if warning_summary:
            print(warning_summary)
        print(
            f"Summary: {len(self.results) - len(failed)}/{len(self.results)} checks passed"
        )
        return 1 if failed else 0


def main() -> int:
    runner = Smokecheck()
    return runner.run()


if __name__ == "__main__":
    raise SystemExit(main())
