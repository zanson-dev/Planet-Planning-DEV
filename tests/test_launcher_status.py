from __future__ import annotations

import json
import os
import socket
import subprocess
import sys
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]


class _HealthHandler(BaseHTTPRequestHandler):
    def do_GET(self):  # noqa: N802
        if self.path != "/__health.json":
            self.send_response(404)
            self.end_headers()
            return

        body = json.dumps(
            {
                "ok": True,
                "checks": {},
                "warnings": [
                    {"component": "startup", "detail": "example"},
                    {"component": "runtime", "detail": "example"},
                ],
                "summary": {"ok": True, "failed_checks": 0, "warning_count": 2},
            }
        ).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format, *args):  # noqa: A003
        return


def _free_port() -> int:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def test_list_servers_reports_health_summary():
    port = _free_port()
    server = HTTPServer(("127.0.0.1", port), _HealthHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        env = os.environ.copy()
        env["FLASK_PORT"] = str(port)
        env["FLASK_HOST"] = "127.0.0.1"
        result = subprocess.run(
            ["bash", "shell/scripts/list_servers.sh"],
            cwd=REPO_ROOT,
            env=env,
            capture_output=True,
            text=True,
            check=True,
        )
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2)

    assert "DB: readable=True" in result.stdout
    assert "Health: health.ok=True failed_checks=0 warnings=2" in result.stdout
    assert "warning_components=runtime,startup" in result.stdout


def test_app_doctor_reports_launcher_and_db_status():
    port = _free_port()
    server = HTTPServer(("127.0.0.1", port), _HealthHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        env = os.environ.copy()
        env["FLASK_PORT"] = str(port)
        env["FLASK_HOST"] = "127.0.0.1"
        env["DOCTOR_SKIP_SMOKECHECK"] = "1"
        result = subprocess.run(
            ["bash", "App.sh", "--doctor"],
            cwd=REPO_ROOT,
            env=env,
            capture_output=True,
            text=True,
            check=True,
        )
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2)

    assert "==> Launcher status" in result.stdout
    assert "DB: readable=True" in result.stdout
    assert "==> DB repair status" in result.stdout
    assert '"readable": true' in result.stdout
    assert "Doctor: smokecheck skipped (DOCTOR_SKIP_SMOKECHECK=1)" in result.stdout


def test_app_doctor_returns_db_exit_code_for_unreadable_db():
    env = os.environ.copy()
    env["DOCTOR_SKIP_SMOKECHECK"] = "1"
    env["DOCTOR_DB_STATUS_JSON"] = json.dumps(
        {
            "db_path": str(REPO_ROOT / "app" / "database" / "planet_planner.sqlite"),
            "exists": True,
            "readable": False,
            "table_count": 0,
            "error": "OperationalError: disk I/O error",
        }
    )
    result = subprocess.run(
        ["bash", "App.sh", "--doctor"],
        cwd=REPO_ROOT,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 2
    assert "Doctor: DB is unreadable." in result.stdout
    assert "Doctor: smokecheck skipped (DOCTOR_SKIP_SMOKECHECK=1)" in result.stdout


def test_app_doctor_returns_smokecheck_exit_code(tmp_path):
    fake_smokecheck = tmp_path / "fake_smokecheck.sh"
    fake_smokecheck.write_text("#!/usr/bin/env bash\nexit 7\n", encoding="utf-8")
    fake_smokecheck.chmod(0o755)

    env = os.environ.copy()
    env["DOCTOR_SKIP_SMOKECHECK"] = "0"
    env["DOCTOR_SMOKECHECK_BIN"] = str(fake_smokecheck)
    env["DOCTOR_DB_STATUS_JSON"] = json.dumps(
        {
            "db_path": str(REPO_ROOT / "app" / "database" / "planet_planner.sqlite"),
            "exists": True,
            "readable": True,
            "table_count": 81,
            "error": "",
        }
    )
    result = subprocess.run(
        ["bash", "App.sh", "--doctor"],
        cwd=REPO_ROOT,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 3
    assert "==> Smokecheck" in result.stdout
    assert "Doctor: smokecheck failed with exit code 7" in result.stdout
