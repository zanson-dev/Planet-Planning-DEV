"""Load Context7 preset snippets for PPP."""

from __future__ import annotations

import json
import os
from functools import lru_cache
from pathlib import Path
from typing import Any


def _repo_root() -> Path:
    return Path(__file__).resolve().parents[3]


def _resolve_path(value: str) -> Path:
    path = Path(value.strip().strip('"')).expanduser()
    if not path.is_absolute():
        path = _repo_root() / path
    return path


def _safe_source_path(path: Path) -> str:
    try:
        return str(path.relative_to(_repo_root()))
    except Exception:
        return path.name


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
    if path_value:
        path = _resolve_path(path_value)
    else:
        path = _repo_root() / "config" / "context7_presets.json"

    if not path.exists():
        return {
            "enabled": False,
            "error": f"Context7 presets not found: {_safe_source_path(path)}",
            "snippets": [],
        }

    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        return {
            "enabled": False,
            "error": f"Context7 presets parse failed ({_safe_source_path(path)}): {exc}",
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
        "source": _safe_source_path(path),
        "total_tokens": raw.get("totalTokens") if isinstance(raw, dict) else None,
        "snippet_count": len(snippets),
        "has_next": bool(pagination.get("hasNext")) if isinstance(pagination, dict) else False,
        "snippets": snippets,
    }
