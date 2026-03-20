from __future__ import annotations

import importlib
import importlib.util
import os
import re
import sqlite3
import sys
import time
from pathlib import Path

import pytest


REPO_ROOT = Path(__file__).resolve().parents[1]
APP_DIR = REPO_ROOT / "app"

repo_str = str(REPO_ROOT)
app_str = str(APP_DIR)

if app_str not in sys.path:
    sys.path.insert(0, app_str)
if repo_str not in sys.path:
    sys.path.insert(0, repo_str)


def _load_app_module():
    module_path = APP_DIR / "app.py"
    spec = importlib.util.spec_from_file_location("kalkyl_app_factory", module_path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Unable to load app module from {module_path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture()
def app_instance():
    os.environ.setdefault("ALLOW_NON_VENV", "1")
    os.environ.setdefault("ENABLE_WORKERS", "0")
    os.environ.setdefault("ENABLE_LOGGING_INIT", "0")
    os.environ.setdefault("ENABLE_DB_MIGRATIONS", "0")
    app_module = _load_app_module()
    app, _socketio = app_module.create_app()
    app.root_path = str(APP_DIR)
    app.jinja_loader.searchpath = [str(APP_DIR / "templates")]
    app.config.update(TESTING=True)
    return app


@pytest.fixture()
def demo_seeded():
    demo_module = importlib.import_module("scripts.demo_data")
    last_error = None
    for attempt in range(1, 3):
        try:
            with demo_module.connect() as conn:
                demo_module.reset_demo_data(conn)
                demo_module.seed_demo_data(conn)
                seeded_status = demo_module.demo_status(conn)
            break
        except sqlite3.OperationalError as exc:
            last_error = exc
            if attempt == 2:
                raise
            time.sleep(0.3 * attempt)
    else:
        raise RuntimeError(f"Unable to seed demo data: {last_error}")
    try:
        yield seeded_status
    finally:
        with demo_module.connect() as conn:
            demo_module.reset_demo_data(conn)


def _extract_csrf_token(html: str) -> str:
    match = re.search(r'name="csrf_token"\s+value="([^"]+)"', html)
    if not match:
        match = re.search(r'<meta\s+name="csrf-token"\s+content="([^"]+)"', html)
    if not match:
        raise AssertionError("csrf_token not found in response")
    return match.group(1)


@pytest.fixture()
def page_csrf_headers():
    def _headers(client, path: str) -> dict[str, str]:
        page = client.get(path)
        assert page.status_code == 200
        token = _extract_csrf_token(page.get_data(as_text=True))
        return {"X-CSRF-Token": token}

    return _headers


@pytest.fixture()
def session_csrf_headers():
    def _headers(client) -> dict[str, str]:
        with client.session_transaction() as session:
            token = session.get("_csrf_token")
        if not token:
            raise AssertionError("csrf token not present in session")
        return {"X-CSRF-Token": str(token)}

    return _headers


@pytest.fixture()
def auth_form_post():
    def _post(client, path: str, data: dict[str, object] | None = None, **kwargs):
        page = client.get(path)
        assert page.status_code == 200
        token = _extract_csrf_token(page.get_data(as_text=True))
        payload = dict(data or {})
        payload["csrf_token"] = token
        return client.post(path, data=payload, **kwargs)

    return _post
