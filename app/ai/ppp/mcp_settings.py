"""Load MCP settings for PPP from a configured JSON file."""

from __future__ import annotations

import json
import os
from functools import lru_cache
from pathlib import Path
from typing import Any
from urllib.parse import urlparse


_LOCAL_HOSTS = {"127.0.0.1", "localhost", "::1"}


def _repo_root() -> Path:
    return Path(__file__).resolve().parents[3]


def _resolve_path(value: str) -> Path:
    path = Path(value.strip().strip('"')).expanduser()
    if not path.is_absolute():
        path = _repo_root() / path
    return path


def _is_local_url(value: str | None) -> bool:
    if not value:
        return False
    try:
        host = (urlparse(value).hostname or "").lower()
    except Exception:
        return False
    return host in _LOCAL_HOSTS


def _merge_servers(raw: dict[str, Any]) -> dict[str, Any]:
    servers: dict[str, Any] = {}
    if isinstance(raw.get("servers"), dict):
        servers.update(raw["servers"])

    mcp_servers = raw.get("mcpServers")
    if isinstance(mcp_servers, dict):
        for group in mcp_servers.values():
            if isinstance(group, dict) and isinstance(group.get("servers"), dict):
                servers.update(group["servers"])

    settings = raw.get("settings")
    if isinstance(settings, dict):
        mcp_settings = settings.get("mcp")
        if isinstance(mcp_settings, dict) and isinstance(mcp_settings.get("servers"), dict):
            servers.update(mcp_settings["servers"])

    return servers


def _safe_source_path(path: Path) -> str:
    try:
        return str(path.relative_to(_repo_root()))
    except Exception:
        return path.name


def _sanitize_server(name: str, config: dict[str, Any]) -> dict[str, Any]:
    entry: dict[str, Any] = {
        "name": str(name),
        "type": str(config.get("type") or ""),
    }
    url = config.get("url") or None
    endpoint = config.get("endpoint") or None
    command = config.get("command") or None
    args = config.get("args") if isinstance(config.get("args"), list) else None

    if url is not None:
        entry["url"] = str(url)
        entry["local_only"] = _is_local_url(entry["url"])
    if endpoint is not None:
        entry["endpoint"] = str(endpoint)
        entry["local_only"] = _is_local_url(entry["endpoint"])
    if command is not None:
        entry["command"] = str(command)
        if "local_only" not in entry:
            entry["local_only"] = True
    if args:
        entry["args"] = [str(arg) for arg in args][:20]

    if isinstance(config.get("headers"), dict):
        entry["auth_required"] = True
    if "local_only" in entry:
        entry["available"] = bool(entry["local_only"])
        if not entry["local_only"]:
            entry["blocked_reason"] = "remote_endpoint"

    return entry


@lru_cache(maxsize=1)
def load_mcp_settings() -> dict[str, Any]:
    """Load and sanitize MCP settings from the configured JSON file."""
    path_value = os.getenv("PPP_MCP_JSON") or os.getenv("MCP_JSON") or ""
    if path_value:
        path = _resolve_path(path_value)
    else:
        path = _repo_root() / ".vscode" / "mcp.json"

    if not path.exists():
        safe_path = _safe_source_path(path)
        return {
            "enabled": False,
            "error": f"MCP config not found: {safe_path}",
            "servers": [],
        }

    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        safe_path = _safe_source_path(path)
        return {
            "enabled": False,
            "error": f"MCP config parse failed ({safe_path}): {exc}",
            "servers": [],
        }

    servers = []
    for name, config in _merge_servers(raw).items():
        if isinstance(config, dict):
            servers.append(_sanitize_server(name, config))

    return {
        "enabled": True,
        "source": _safe_source_path(path),
        "server_count": len(servers),
        "servers": servers,
    }
