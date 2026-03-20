"""Load Context7 preset snippets for PPP."""

from __future__ import annotations

import json
import os
from functools import lru_cache
from pathlib import Path
from typing import Any

from .sandbox import PPPSandboxError, ensure_within_ppp, resolve_ppp_path, safe_source_path


def _resolve_path(value: str) -> Path:
    return ensure_within_ppp(value.strip().strip('"'))


def _truncate_text(value: str, *, limit: int = 180) -> str:
    if len(value) <= limit:
        return value
    return value[:limit] + "..."


def _sanitize_snippet(item: dict[str, Any]) -> dict[str, Any]:
    code_preview = ""
    code_lang = ""
    code_list = item.get("codeList")
    if isinstance(code_list, list) and code_list:
        first = code_list[0]
        if isinstance(first, dict):
            code_preview = str(first.get("code") or "")
            code_lang = str(first.get("language") or "")
    return {
        "title": _truncate_text(str(item.get("codeTitle") or "")),
        "description": _truncate_text(str(item.get("codeDescription") or "")),
        "language": str(item.get("codeLanguage") or ""),
        "page_title": _truncate_text(str(item.get("pageTitle") or "")),
        "code_id": str(item.get("codeId") or ""),
        "code_preview": _truncate_text(code_preview, limit=200),
        "code_preview_language": code_lang,
        "tokens": item.get("codeTokens"),
    }


@lru_cache(maxsize=1)
def load_context7_presets() -> dict[str, Any]:
    """Load and sanitize Context7 presets from the configured JSON file."""
    path_value = os.getenv("CONTEXT7_PRESETS_JSON") or os.getenv("CONFIG_CONTEXT7") or ""
    try:
        path = _resolve_path(path_value) if path_value else resolve_ppp_path("config", "context7_presets.json")
    except PPPSandboxError as exc:
        return {
            "enabled": False,
            "error": str(exc),
            "snippets": [],
        }

    if not path.exists():
        return {
            "enabled": False,
            "error": f"Context7 presets not found: {safe_source_path(path)}",
            "snippets": [],
        }

    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        return {
            "enabled": False,
            "error": f"Context7 presets parse failed ({safe_source_path(path)}): {exc}",
            "snippets": [],
        }

    snippets_raw = raw.get("snippets") if isinstance(raw, dict) else []
    snippets: list[dict[str, Any]] = []
    if isinstance(snippets_raw, list):
        for item in snippets_raw[:8]:
            if isinstance(item, dict):
                snippets.append(_sanitize_snippet(item))

    pagination = raw.get("pagination") if isinstance(raw, dict) else {}
    return {
        "enabled": True,
        "source": safe_source_path(path),
        "total_tokens": raw.get("totalTokens") if isinstance(raw, dict) else None,
        "snippet_count": len(snippets),
        "has_next": bool(pagination.get("hasNext")) if isinstance(pagination, dict) else False,
        "snippets": snippets,
    }
