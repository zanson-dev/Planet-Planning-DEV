from __future__ import annotations

import os
import sys
import types
import logging


def test_feature_flags_can_disable_optional_modules(monkeypatch):
    monkeypatch.setenv("ALLOW_NON_VENV", "1")
    monkeypatch.setenv("ENABLE_WORKERS", "0")
    monkeypatch.setenv("ENABLE_LOGGING_INIT", "0")
    monkeypatch.setenv("ENABLE_DB_MIGRATIONS", "0")
    monkeypatch.setenv("FEATURE_DASHBOARDS_ENABLED", "0")
    monkeypatch.setenv("FEATURE_INVOICES_ENABLED", "0")
    monkeypatch.setenv("FEATURE_PPP_ENABLED", "0")

    from tests.conftest import _load_app_module

    app_module = _load_app_module()
    app, _socketio = app_module.create_app()
    app.root_path = os.path.join(os.getcwd(), "app")
    app.jinja_loader.searchpath = [os.path.join(app.root_path, "templates")]
    app.config.update(TESTING=True)

    routes = {rule.rule for rule in app.url_map.iter_rules()}
    assert "/dashboards" not in routes
    assert "/invoices/outgoing" not in routes
    assert "/api/ppp/message" not in routes

    with app.test_request_context("/config/navigation"):
        from scaffold.navigation import get_filtered_navigation

        nav = get_filtered_navigation()
        ids = {item.get("id") for item in nav.get("sidebar", [])}
        assert "dashboards" not in ids
        assert "invoices" not in ids


def test_feature_profile_slim_disables_optional_modules(monkeypatch):
    monkeypatch.setenv("ALLOW_NON_VENV", "1")
    monkeypatch.setenv("ENABLE_WORKERS", "0")
    monkeypatch.setenv("ENABLE_LOGGING_INIT", "0")
    monkeypatch.setenv("ENABLE_DB_MIGRATIONS", "0")
    monkeypatch.setenv("FEATURE_PROFILE", "slim")
    monkeypatch.delenv("FEATURE_DASHBOARDS_ENABLED", raising=False)
    monkeypatch.delenv("FEATURE_INVOICES_ENABLED", raising=False)
    monkeypatch.delenv("FEATURE_PPP_ENABLED", raising=False)

    from tests.conftest import _load_app_module

    app_module = _load_app_module()
    app, _socketio = app_module.create_app()
    app.root_path = os.path.join(os.getcwd(), "app")
    app.jinja_loader.searchpath = [os.path.join(app.root_path, "templates")]
    app.config.update(TESTING=True)

    assert app.config["FEATURE_PROFILE"] == "slim"
    assert app.config["FEATURE_DASHBOARDS_ENABLED"] is False
    assert app.config["FEATURE_INVOICES_ENABLED"] is False
    assert app.config["FEATURE_PPP_ENABLED"] is False


def test_startup_flags_disable_worker_and_logging_init(monkeypatch):
    monkeypatch.setenv("ALLOW_NON_VENV", "1")
    monkeypatch.setenv("ENABLE_WORKERS", "0")
    monkeypatch.setenv("ENABLE_LOGGING_INIT", "0")
    monkeypatch.setenv("ENABLE_DB_MIGRATIONS", "0")

    from tests.conftest import _load_app_module

    worker_started = {"called": False}
    logging_started = {"called": False}

    def fake_start_worker():
        worker_started["called"] = True

    fake_worker_module = types.ModuleType("workers.worker_engine")
    fake_worker_module.start_worker = fake_start_worker

    fake_logging_module = types.ModuleType("logging_system")

    def fake_init_app(_app):
        logging_started["called"] = True

    fake_logging_module.init_app = fake_init_app

    monkeypatch.setitem(sys.modules, "workers.worker_engine", fake_worker_module)
    monkeypatch.setitem(sys.modules, "logging_system", fake_logging_module)

    app_module = _load_app_module()
    app, _socketio = app_module.create_app()
    app.root_path = os.path.join(os.getcwd(), "app")
    app.jinja_loader.searchpath = [os.path.join(app.root_path, "templates")]
    app.config.update(TESTING=True)

    assert app.config["ENABLE_WORKERS"] is False
    assert app.config["ENABLE_LOGGING_INIT"] is False
    assert worker_started["called"] is False
    assert logging_started["called"] is False


def test_startup_flags_disable_database_init(monkeypatch):
    monkeypatch.setenv("ALLOW_NON_VENV", "1")
    monkeypatch.setenv("ENABLE_WORKERS", "0")
    monkeypatch.setenv("ENABLE_LOGGING_INIT", "0")
    monkeypatch.setenv("ENABLE_DB_INIT", "0")
    monkeypatch.setenv("ENABLE_DB_MIGRATIONS", "0")

    from tests.conftest import _load_app_module

    app_module = _load_app_module()
    db_init_called = {"called": False}

    def fake_init_database(*_args, **_kwargs):
        db_init_called["called"] = True

    monkeypatch.setattr(app_module, "init_database", fake_init_database)

    app, _socketio = app_module.create_app()
    app.root_path = os.path.join(os.getcwd(), "app")
    app.jinja_loader.searchpath = [os.path.join(app.root_path, "templates")]
    app.config.update(TESTING=True)

    assert app.config["ENABLE_DB_INIT"] is False
    assert app.config["ENABLE_DB_MIGRATIONS"] is False
    assert db_init_called["called"] is False


def test_startup_flags_disable_socket_init(monkeypatch):
    monkeypatch.setenv("ALLOW_NON_VENV", "1")
    monkeypatch.setenv("ENABLE_WORKERS", "0")
    monkeypatch.setenv("ENABLE_LOGGING_INIT", "0")
    monkeypatch.setenv("ENABLE_DB_MIGRATIONS", "0")
    monkeypatch.setenv("ENABLE_SOCKET", "0")

    from tests.conftest import _load_app_module

    app_module = _load_app_module()
    socket_init_called = {"called": False}

    def fake_init_socket(_app):
        socket_init_called["called"] = True
        return object()

    monkeypatch.setattr(app_module, "init_socket", fake_init_socket)

    app, socketio = app_module.create_app()
    app.root_path = os.path.join(os.getcwd(), "app")
    app.jinja_loader.searchpath = [os.path.join(app.root_path, "templates")]
    app.config.update(TESTING=True)

    assert app.config["ENABLE_SOCKET"] is False
    assert socket_init_called["called"] is False
    assert "socketio" not in app.extensions
    assert socketio is not None

    client = app.test_client()
    response = client.get("/__health.json")
    payload = response.get_json()

    assert response.status_code == 200
    assert payload is not None
    assert payload["ok"] is True
    assert payload["checks"]["socketio"] == "disabled"


def test_runtime_config_uses_env_for_debug_and_secret(monkeypatch):
    monkeypatch.setenv("ALLOW_NON_VENV", "1")
    monkeypatch.setenv("ENABLE_WORKERS", "0")
    monkeypatch.setenv("ENABLE_LOGGING_INIT", "0")
    monkeypatch.setenv("ENABLE_DB_MIGRATIONS", "0")
    monkeypatch.setenv("APP_DEBUG", "0")
    monkeypatch.setenv("SECRET_KEY", "roadmap-secret")
    monkeypatch.setenv("ALLOW_UNSAFE_WERKZEUG", "0")
    monkeypatch.setenv("SERVER_GATE", "5055")
    monkeypatch.setenv("SERVER_PATH", "0.0.0.0")

    from tests.conftest import _load_app_module

    app_module = _load_app_module()
    app, _socketio = app_module.create_app()

    assert app.secret_key == "roadmap-secret"
    assert app.config["SECRET_KEY"] == "roadmap-secret"
    assert app.config["DEBUG"] is False
    assert app.debug is False
    assert app.config["ALLOW_UNSAFE_WERKZEUG"] is False
    assert app.config["SERVER_GATE"] == 5055
    assert app.config["SERVER_PATH"] == "0.0.0.0"


def test_runtime_config_accepts_legacy_debug_env(monkeypatch):
    monkeypatch.setenv("ALLOW_NON_VENV", "1")
    monkeypatch.setenv("ENABLE_WORKERS", "0")
    monkeypatch.setenv("ENABLE_LOGGING_INIT", "0")
    monkeypatch.setenv("ENABLE_DB_MIGRATIONS", "0")
    monkeypatch.delenv("APP_DEBUG", raising=False)
    monkeypatch.setenv("DEBUG", "1")

    from tests.conftest import _load_app_module

    app_module = _load_app_module()
    app, _socketio = app_module.create_app()

    assert app.config["DEBUG"] is True
    assert app.debug is True


def test_startup_failures_are_logged_and_exposed(monkeypatch, caplog):
    monkeypatch.setenv("ALLOW_NON_VENV", "1")
    monkeypatch.setenv("ENABLE_WORKERS", "1")
    monkeypatch.setenv("ENABLE_LOGGING_INIT", "1")
    monkeypatch.setenv("ENABLE_DB_MIGRATIONS", "0")

    from tests.conftest import _load_app_module

    fake_worker_module = types.ModuleType("workers.worker_engine")

    def fake_start_worker():
        raise RuntimeError("worker exploded")

    fake_worker_module.start_worker = fake_start_worker

    fake_logging_module = types.ModuleType("logging_system")

    def fake_init_app(_app):
        raise RuntimeError("logging exploded")

    fake_logging_module.init_app = fake_init_app
    fake_logging_module.get_blueprints = lambda: []

    monkeypatch.setitem(sys.modules, "workers.worker_engine", fake_worker_module)
    monkeypatch.setitem(sys.modules, "logging_system", fake_logging_module)

    caplog.set_level(logging.WARNING)
    app_module = _load_app_module()
    app, _socketio = app_module.create_app()

    warnings = app.config["STARTUP_WARNINGS"]
    components = {item["component"] for item in warnings}

    assert "logging_init" in components
    assert "worker_start" in components
    assert "[logging_init]" in caplog.text
    assert "[worker_start]" in caplog.text

    client = app.test_client()
    response = client.get("/__health.json")
    payload = response.get_json()

    assert response.status_code in {200, 500}
    assert payload is not None
    assert "startup_warnings" in payload["checks"]


def test_internal_logging_init_failures_are_logged(monkeypatch, caplog):
    monkeypatch.setenv("ALLOW_NON_VENV", "1")
    monkeypatch.setenv("ENABLE_WORKERS", "0")
    monkeypatch.setenv("ENABLE_LOGGING_INIT", "1")
    monkeypatch.setenv("ENABLE_DB_MIGRATIONS", "0")

    from tests.conftest import _load_app_module
    import logging_system

    def fake_apply_logging_config(_app):
        raise RuntimeError("config exploded")

    monkeypatch.setattr(logging_system, "apply_logging_config", fake_apply_logging_config)

    caplog.set_level(logging.WARNING)
    app_module = _load_app_module()
    app, _socketio = app_module.create_app()

    warnings = app.config["STARTUP_WARNINGS"]
    components = {item["component"] for item in warnings}

    assert "logging_init" in components
    assert "[logging_init]" in caplog.text


def test_runtime_warning_is_exposed_for_scaffold_fallback(monkeypatch, app_instance):
    monkeypatch.setattr(
        "services.settings_service.SettingsService.get",
        lambda *_args, **_kwargs: (_ for _ in ()).throw(RuntimeError("settings exploded")),
    )

    client = app_instance.test_client()
    with client.session_transaction() as session:
        session["user"] = {"user_id": 1, "roles": ["ADMIN"]}
        session["roles"] = ["ADMIN"]

    nav_response = client.get("/config/navigation")
    assert nav_response.status_code == 200

    health_response = client.get("/__health.json")
    payload = health_response.get_json()

    assert payload is not None
    runtime_warnings = payload["checks"].get("runtime_warnings") or []
    components = {item["component"] for item in runtime_warnings}
    assert "scaffold_user_settings" in components


def test_runtime_warning_is_exposed_for_scaffold_badges(monkeypatch, app_instance):
    monkeypatch.setattr(
        "scaffold.navigation._count",
        lambda *_args, **_kwargs: (_ for _ in ()).throw(RuntimeError("badge exploded")),
    )
    monkeypatch.setattr("scaffold.navigation._load_user_settings", lambda *_args, **_kwargs: {})

    from flask import g, session
    from scaffold.navigation import get_filtered_navigation

    class DummyDb:
        def close(self):
            return None

    with app_instance.test_request_context("/config/navigation"):
        session["user"] = {"user_id": 1, "roles": ["ADMIN"]}
        session["roles"] = ["ADMIN"]
        g.db = DummyDb()
        payload = get_filtered_navigation()
        assert "sidebar" in payload

    client = app_instance.test_client()
    health_response = client.get("/__health.json")
    payload = health_response.get_json()

    assert payload is not None
    runtime_warnings = payload["checks"].get("runtime_warnings") or []
    components = {item["component"] for item in runtime_warnings}
    assert "scaffold_badges" in components
