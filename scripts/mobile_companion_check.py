#!/usr/bin/env python3
"""Structural readiness check for the Planet Planner mobile companion."""

from __future__ import annotations

import importlib
import json
import sys
from dataclasses import dataclass
from pathlib import Path


@dataclass
class CheckResult:
    name: str
    ok: bool
    detail: str


class MobileCompanionCheck:
    def __init__(self) -> None:
        self.repo_root = Path(__file__).resolve().parents[1]
        self.root = self.repo_root / "pp_mobile_companion"
        self.results: list[CheckResult] = []
        self.backend_app = None
        self.backend_runtime_available = False

    def companion_runtime_missing(self) -> list[str]:
        required_modules = {
            "flask": "Flask",
            "flask_sqlalchemy": "Flask-SQLAlchemy",
            "flask_migrate": "Flask-Migrate",
            "flask_jwt_extended": "Flask-JWT-Extended",
            "marshmallow": "marshmallow",
        }
        missing = []
        for module_name, package_name in required_modules.items():
            try:
                importlib.import_module(module_name)
            except Exception:
                missing.append(package_name)
        return missing

    def add(self, name: str, ok: bool, detail: str) -> None:
        self.results.append(CheckResult(name=name, ok=ok, detail=detail))

    def run_check(self, name: str, fn) -> None:
        try:
            detail = fn()
        except Exception as exc:
            self.add(name, False, str(exc))
            return
        self.add(name, True, detail)

    def check_root_layout(self) -> str:
        required = [
            self.root / "README.md",
            self.root / "cleanup_plan.md",
            self.root / "backend",
            self.root / "mobile_app",
        ]
        missing = [str(path.relative_to(self.repo_root)) for path in required if not path.exists()]
        if missing:
            raise RuntimeError(f"missing companion files: {', '.join(missing)}")
        return "companion root, backend, mobile app, and planning docs exist"

    def check_backend_layout(self) -> str:
        required = [
            self.root / "backend" / "run.py",
            self.root / "backend" / "requirements.txt",
            self.root / "backend" / "app" / "__init__.py",
            self.root / "backend" / "app" / "config.py",
            self.root / "backend" / "app" / "api" / "mobile" / "auth.py",
            self.root / "backend" / "app" / "api" / "mobile" / "dashboard.py",
            self.root / "backend" / "app" / "api" / "mobile" / "work_orders.py",
            self.root / "backend" / "app" / "api" / "mobile" / "time_entries.py",
            self.root / "backend" / "app" / "api" / "mobile" / "diary.py",
            self.root / "backend" / "app" / "api" / "mobile" / "trips.py",
            self.root / "backend" / "app" / "integrations" / "main_app" / "auth_adapter.py",
            self.root / "backend" / "app" / "integrations" / "main_app" / "contracts.py",
            self.root / "backend" / "app" / "integrations" / "main_app" / "mock_gateway.py",
        ]
        missing = [str(path.relative_to(self.repo_root)) for path in required if not path.exists()]
        if missing:
            raise RuntimeError(f"missing backend files: {', '.join(missing)}")
        return "backend API skeleton exists"

    def check_backend_contract(self) -> str:
        app_init = (self.root / "backend" / "app" / "__init__.py").read_text(encoding="utf-8")
        config_py = (self.root / "backend" / "app" / "config.py").read_text(encoding="utf-8")
        auth_adapter = (
            self.root / "backend" / "app" / "integrations" / "main_app" / "auth_adapter.py"
        ).read_text(encoding="utf-8")
        contracts_py = (
            self.root / "backend" / "app" / "integrations" / "main_app" / "contracts.py"
        ).read_text(encoding="utf-8")
        mock_gateway_py = (
            self.root / "backend" / "app" / "integrations" / "main_app" / "mock_gateway.py"
        ).read_text(encoding="utf-8")
        auth_api = (
            self.root / "backend" / "app" / "api" / "mobile" / "auth.py"
        ).read_text(encoding="utf-8")
        work_orders_api = (
            self.root / "backend" / "app" / "api" / "mobile" / "work_orders.py"
        ).read_text(encoding="utf-8")
        work_orders_service = (
            self.root / "backend" / "app" / "services" / "work_orders.py"
        ).read_text(encoding="utf-8")
        time_entries_api = (
            self.root / "backend" / "app" / "api" / "mobile" / "time_entries.py"
        ).read_text(encoding="utf-8")
        time_tracking_service = (
            self.root / "backend" / "app" / "services" / "time_tracking.py"
        ).read_text(encoding="utf-8")
        expected_tokens = [
            "def create_app()",
            "app.config.from_object(Config)",
            "app.register_blueprint(auth_bp)",
            "app.register_blueprint(dashboard_bp)",
            "app.register_blueprint(work_orders_bp)",
            "app.register_blueprint(time_entries_bp)",
            "app.register_blueprint(diary_bp)",
            "app.register_blueprint(trips_bp)",
            "@app.get('/health')",
        ]
        missing = [token for token in expected_tokens if token not in app_init]
        if missing:
            raise RuntimeError(f"backend contract missing: {', '.join(missing)}")
        expected_config_tokens = [
            "PP_MOBILE_DATABASE_URI",
            "PP_MOBILE_JWT_SECRET_KEY",
            "PP_MOBILE_AUTH_MODE",
            "PP_MOBILE_MAIN_APP_AUTH_BRIDGE",
        ]
        missing_config = [token for token in expected_config_tokens if token not in config_py]
        if missing_config:
            raise RuntimeError(f"backend config missing: {', '.join(missing_config)}")
        expected_adapter_tokens = [
            "class MobileUserIdentity",
            "def resolve_mobile_identity",
            "def build_mobile_auth_contract",
            "main_app_adapter",
        ]
        missing_adapter = [token for token in expected_adapter_tokens if token not in auth_adapter]
        if missing_adapter:
            raise RuntimeError(f"auth adapter missing: {', '.join(missing_adapter)}")
        expected_contract_tokens = [
            "MOBILE_WORK_ORDER_CONTRACT_VERSION",
            "MOBILE_TIME_ENTRY_CONTRACT_VERSION",
            "class MobileWorkOrderContract",
            "class MobileTimeEntryContract",
            "def build_mobile_work_order_contract",
            "def serialize_mobile_work_order_contract",
            "def build_mobile_time_entry_contract",
            "def serialize_mobile_time_entry_contract",
        ]
        missing_contracts = [token for token in expected_contract_tokens if token not in contracts_py]
        if missing_contracts:
            raise RuntimeError(f"shared contracts missing: {', '.join(missing_contracts)}")
        expected_gateway_tokens = [
            "def list_mobile_work_orders_for_user",
            "def create_mobile_time_entry_for_user",
            "demo-project-1",
            "demo-project-2",
        ]
        missing_gateway = [token for token in expected_gateway_tokens if token not in mock_gateway_py]
        if missing_gateway:
            raise RuntimeError(f"mock gateway missing: {', '.join(missing_gateway)}")
        expected_auth_api_tokens = [
            "resolve_mobile_identity",
            "build_mobile_auth_contract",
            "auth_mode = current_app.config.get('MOBILE_AUTH_MODE', 'demo')",
            "additional_claims",
        ]
        missing_auth_api = [token for token in expected_auth_api_tokens if token not in auth_api]
        if missing_auth_api:
            raise RuntimeError(f"mobile auth API missing: {', '.join(missing_auth_api)}")
        expected_work_order_tokens = [
            "shared_contract",
            "main_app_mock_gateway",
        ]
        missing_work_order_api = [
            token for token in expected_work_order_tokens if token not in work_orders_api
        ]
        if missing_work_order_api:
            raise RuntimeError(f"mobile work order API missing: {', '.join(missing_work_order_api)}")
        expected_work_order_service_tokens = [
            "build_mobile_work_order_contract",
            "serialize_mobile_work_order_contract",
            "list_mobile_work_orders_for_user",
        ]
        missing_work_order_service = [
            token for token in expected_work_order_service_tokens if token not in work_orders_service
        ]
        if missing_work_order_service:
            raise RuntimeError(
                f"mobile work order service missing: {', '.join(missing_work_order_service)}"
            )
        expected_time_api_tokens = [
            "shared_contract': 'mobile_time_entry'",
            "main_app_mock_gateway",
        ]
        missing_time_api = [
            token for token in expected_time_api_tokens if token not in time_entries_api
        ]
        if missing_time_api:
            raise RuntimeError(f"mobile time API missing: {', '.join(missing_time_api)}")
        expected_time_service_tokens = [
            "build_mobile_time_entry_contract",
            "serialize_mobile_time_entry_contract",
            "create_mobile_time_entry_for_user",
        ]
        missing_time_service = [
            token for token in expected_time_service_tokens if token not in time_tracking_service
        ]
        if missing_time_service:
            raise RuntimeError(
                f"mobile time service missing: {', '.join(missing_time_service)}"
            )
        return "backend app factory and health/API registrations look intact"

    def check_mobile_layout(self) -> str:
        required = [
            self.root / "mobile_app" / "pubspec.yaml",
            self.root / "mobile_app" / "lib" / "main.dart",
            self.root / "mobile_app" / "lib" / "app" / "app.dart",
            self.root / "mobile_app" / "lib" / "app" / "router.dart",
            self.root / "mobile_app" / "lib" / "features" / "dashboard" / "dashboard_screen.dart",
            self.root / "mobile_app" / "lib" / "features" / "work_orders" / "work_orders_screen.dart",
            self.root / "mobile_app" / "lib" / "features" / "time_tracking" / "time_entries_screen.dart",
            self.root / "mobile_app" / "lib" / "features" / "diary" / "diary_screen.dart",
            self.root / "mobile_app" / "lib" / "features" / "trips" / "trips_screen.dart",
            self.root / "mobile_app" / "test" / "widget_test.dart",
        ]
        missing = [str(path.relative_to(self.repo_root)) for path in required if not path.exists()]
        if missing:
            raise RuntimeError(f"missing mobile files: {', '.join(missing)}")
        return "Flutter skeleton and feature screens exist"

    def check_mobile_contract(self) -> str:
        pubspec = (self.root / "mobile_app" / "pubspec.yaml").read_text(encoding="utf-8")
        router = (self.root / "mobile_app" / "lib" / "app" / "router.dart").read_text(
            encoding="utf-8"
        )
        main_dart = (self.root / "mobile_app" / "lib" / "main.dart").read_text(encoding="utf-8")

        expected_pubspec = [
            "flutter_riverpod",
            "go_router",
            "dio",
        ]
        missing_pubspec = [token for token in expected_pubspec if token not in pubspec]
        if missing_pubspec:
            raise RuntimeError(f"mobile dependencies missing: {', '.join(missing_pubspec)}")

        expected_routes = [
            "DashboardScreen",
            "WorkOrdersScreen",
            "TimeEntriesScreen",
            "DiaryScreen",
            "TripsScreen",
            "path: '/'",
            "path: '/work-orders'",
            "path: '/time'",
            "path: '/diary'",
            "path: '/trips'",
        ]
        missing_routes = [token for token in expected_routes if token not in router]
        if missing_routes:
            raise RuntimeError(f"mobile router missing: {', '.join(missing_routes)}")

        if "PlanetPlannerApp" not in main_dart or "ProviderScope" not in main_dart:
            raise RuntimeError("mobile entrypoint missing app bootstrap contract")
        return "Flutter app entrypoint and router contract look intact"

    def check_backend_runtime(self) -> str:
        missing_runtime = self.companion_runtime_missing()
        if missing_runtime:
            return (
                "companion backend runtime probe skipped in main baseline because companion-only "
                f"packages are not installed here: {', '.join(missing_runtime)}"
            )

        backend_root = self.root / "backend"
        if str(backend_root) not in sys.path:
            sys.path.insert(0, str(backend_root))

        for module_name in list(sys.modules):
            if module_name == "app" or module_name.startswith("app."):
                del sys.modules[module_name]

        app_module = importlib.import_module("app")
        create_app = getattr(app_module, "create_app", None)
        if create_app is None:
            raise RuntimeError("companion backend missing create_app()")

        app = create_app()
        self.backend_app = app
        self.backend_runtime_available = True
        routes = sorted(rule.rule for rule in app.url_map.iter_rules())
        expected = [
            "/health",
            "/api/mobile/auth/login",
            "/api/mobile/dashboard",
            "/api/mobile/work-orders",
            "/api/mobile/time-entries",
            "/api/mobile/diary",
            "/api/mobile/trips",
            "/api/mobile/trips/<int:trip_id>/classify",
        ]
        missing = [route for route in expected if route not in routes]
        if missing:
            raise RuntimeError(f"companion backend routes missing: {', '.join(missing)}")
        return f"companion backend app boots with {len(routes)} routes"

    def check_backend_health_and_contracts(self) -> str:
        if not self.backend_runtime_available:
            return "companion backend health probe skipped until companion runtime packages are installed"
        if self.backend_app is None:
            raise RuntimeError("companion backend app not initialized")

        client = self.backend_app.test_client()
        checks = {}

        health = client.get("/health")
        checks["/health"] = health.status_code
        if health.status_code != 200 or (health.get_json(silent=True) or {}).get("status") != "ok":
            raise RuntimeError("companion /health is not returning {'status': 'ok'}")

        login = client.post("/api/mobile/auth/login", json={"email": "demo@example.com"})
        checks["/api/mobile/auth/login"] = login.status_code
        login_payload = login.get_json(silent=True) or {}
        token = (((login_payload.get("data") or {}).get("access_token")) or "").strip()
        if login.status_code != 200 or not token:
            raise RuntimeError("companion login endpoint is not returning an access token")

        dashboard = client.get("/api/mobile/dashboard")
        checks["/api/mobile/dashboard"] = dashboard.status_code
        dashboard_payload = dashboard.get_json(silent=True) or {}
        quick_actions = ((dashboard_payload.get("data") or {}).get("quick_actions")) or []
        if dashboard.status_code != 200 or not quick_actions:
            raise RuntimeError("companion dashboard endpoint is not returning quick actions")

        work_orders = client.get("/api/mobile/work-orders")
        checks["/api/mobile/work-orders"] = work_orders.status_code
        if work_orders.status_code != 200:
            raise RuntimeError("companion work orders endpoint is not reachable")

        return json.dumps(checks, ensure_ascii=True)

    def run(self) -> int:
        checks = [
            ("companion-root", self.check_root_layout),
            ("companion-backend-layout", self.check_backend_layout),
            ("companion-backend-contract", self.check_backend_contract),
            ("companion-mobile-layout", self.check_mobile_layout),
            ("companion-mobile-contract", self.check_mobile_contract),
            ("companion-backend-runtime", self.check_backend_runtime),
            ("companion-backend-health", self.check_backend_health_and_contracts),
        ]
        for name, fn in checks:
            self.run_check(name, fn)

        failed = [result for result in self.results if not result.ok]
        for result in self.results:
            status = "PASS" if result.ok else "FAIL"
            print(f"[{status}] {result.name}: {result.detail}")

        print()
        print(f"Summary: {len(self.results) - len(failed)}/{len(self.results)} checks passed")
        return 1 if failed else 0


def main() -> int:
    return MobileCompanionCheck().run()


if __name__ == "__main__":
    raise SystemExit(main())
