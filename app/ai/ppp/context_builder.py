"""PPP context builder that limits data to approved sources."""

from __future__ import annotations

import json
from datetime import datetime
from typing import Any

from dao.cache_dao import CacheDAO
from dao.gantt_task_dao import GanttTaskDAO
from dao.project_dao import ProjectDAO
from logging_system.models.event_log import EventLogStore
from .contracts import enforce_context_contract


PII_KEYS = {
    "email",
    "email_address",
    "phone",
    "phone_number",
    "address",
    "password",
    "token",
    "secret",
    "api_key",
    "access_token",
}


def _truncate_text(value: str, *, limit: int = 400) -> str:
    """Trim large text blobs to keep context small."""
    if len(value) <= limit:
        return value
    return value[:limit] + "..."


def _strip_pii(value: Any, *, depth: int = 0) -> Any:
    """Strip obvious PII fields and overly large payloads."""
    if depth > 6:
        return "[TRUNCATED]"
    if value is None:
        return None
    if isinstance(value, (int, float, bool)):
        return value
    if isinstance(value, str):
        return _truncate_text(value)
    if isinstance(value, list):
        return [_strip_pii(v, depth=depth + 1) for v in value[:50]]
    if isinstance(value, dict):
        cleaned: dict[str, Any] = {}
        for k, v in list(value.items())[:200]:
            key = str(k)
            if key.lower() in PII_KEYS:
                cleaned[key] = "[REDACTED]"
            else:
                cleaned[key] = _strip_pii(v, depth=depth + 1)
        return cleaned
    return _truncate_text(str(value))


def _parse_payload(payload_json: str | None) -> dict[str, Any]:
    """Parse a JSON payload safely."""
    if not payload_json:
        return {}
    try:
        data = json.loads(payload_json)
        if isinstance(data, dict):
            return data
        return {}
    except Exception:
        return {}


def _safe_date(date_str: str | None) -> datetime | None:
    """Parse a YYYY-MM-DD date string safely."""
    if not date_str:
        return None
    try:
        return datetime.strptime(str(date_str), "%Y-%m-%d")
    except Exception:
        return None


def _safe_project_row(row: Any) -> dict[str, Any] | None:
    """Return a safe project payload from a DB row."""
    if not row:
        return None
    return {
        "project_id": row["project_id"] if "project_id" in row.keys() else row.get("project_id"),
        "name": row["project"] if "project" in row.keys() else row.get("project"),
        "description": row["description"] if "description" in row.keys() else row.get("description"),
    }


def _safe_task_row(row: Any) -> dict[str, Any]:
    """Return a safe gantt task payload from a DB row."""
    keys = row.keys() if hasattr(row, "keys") else []
    def _get(key: str, default: Any = None) -> Any:
        if hasattr(row, "__getitem__") and key in keys:
            return row[key]
        if isinstance(row, dict):
            return row.get(key, default)
        return default

    return {
        "task_id": _get("task_id"),
        "name": _get("name"),
        "start": _get("start"),
        "end": _get("end"),
        "progress": _get("progress"),
        "assigned_to": _get("assigned_to"),
        "dependencies": _get("dependencies"),
        "group_id": _get("group_id"),
        "type": _get("type"),
    }


def build_context(
    *,
    db: Any,
    user: dict[str, Any] | None,
    roles: list[str] | None,
    permissions: list[str] | None,
    page: str | None,
    ui_context: dict[str, Any] | None,
    selected_task_ids: list[int] | None,
) -> dict[str, Any]:
    """Build a sanitized context bundle for PPP."""
    safe_roles = [str(r) for r in (roles or [])][:20]
    safe_permissions = [str(p) for p in (permissions or [])][:50]
    user_id = None
    if user:
        user_id = user.get("user_id") or user.get("id")

    safe_user = {
        "user_id": user_id,
        "username": user.get("username") if user else None,
        "roles": safe_roles,
        "permissions": safe_permissions,
    }

    ui_context = ui_context or {}
    page = page or ui_context.get("current_page") or ""
    project_id = ui_context.get("projectId") or ui_context.get("project_id")
    try:
        project_id = int(project_id) if project_id is not None else None
    except Exception:
        project_id = None

    project = None
    if db and project_id:
        try:
            project = _safe_project_row(ProjectDAO(db).get(project_id))
        except Exception:
            project = None

    project_documents = None
    if db and project_id:
        try:
            from services.project_query_service import ProjectQueryService

            bundle = ProjectQueryService(db).get_project_documents_bundle(project_id)
            if bundle:
                project_documents = {
                    "summary": _strip_pii(bundle.get("summary") or {}),
                    "documents": _strip_pii((bundle.get("documents") or [])[:8]),
                    "approvals": _strip_pii((bundle.get("approvals") or [])[:6]),
                    "revision_log": _strip_pii((bundle.get("revision_log") or [])[:6]),
                    "linked_flows": _strip_pii((bundle.get("linked_flows") or [])[:6]),
                }
        except Exception:
            project_documents = None

    gantt_tasks: list[dict[str, Any]] = []
    if db and project_id:
        try:
            rows = GanttTaskDAO(db).list_for_project(project_id)
            gantt_tasks = [_safe_task_row(r) for r in rows][:200]
        except Exception:
            gantt_tasks = []

    selected_tasks: list[dict[str, Any]] = []
    if selected_task_ids:
        selected_set = set()
        for tid in selected_task_ids:
            try:
                selected_set.add(int(tid))
            except Exception:
                continue
        selected_tasks = [t for t in gantt_tasks if t.get("task_id") in selected_set][:50]

    events: list[dict[str, Any]] = []
    related_errors: list[dict[str, Any]] = []
    if db and user_id:
        try:
            raw_events = EventLogStore(db).list(limit=50, actor_user_id=int(user_id))
        except Exception:
            raw_events = []
        for row in raw_events:
            payload = _parse_payload(row.get("payload_json"))
            evt = {
                "event_id": row.get("event_id"),
                "created_at": row.get("created_at"),
                "event_type": row.get("event_type"),
                "level": row.get("level"),
                "route": row.get("route"),
                "method": row.get("method"),
                "status_code": row.get("status_code"),
                "message": row.get("message"),
                "payload": _strip_pii(payload),
            }
            events.append(evt)
            if evt["level"] == "error" or evt["event_type"] == "exception":
                related_errors.append(evt)

    raw_contexts = ui_context.get("contexts") if isinstance(ui_context, dict) else {}
    context_keys = list(raw_contexts.keys())[:10] if isinstance(raw_contexts, dict) else []
    ui_context_safe = {
        "current_page": page,
        "projectId": project_id,
        "validation_errors": _strip_pii(ui_context.get("validation_errors") if isinstance(ui_context, dict) else []),
        "context_keys": context_keys,
    }

    repo_workflow = None
    if db:
        try:
            repo_workflow = CacheDAO(db).get("repo_workflow.last_event")
        except Exception:
            repo_workflow = None

    why_this_data = [
        "current_page: page-specific guidance and suggestions.",
        "user: role-aware responses and permission-safe language.",
        "active_project: project-specific context.",
        "project_documents: document readiness, approvals and revision state for safe review flows.",
        "selected_tasks: focus on user-selected work items.",
        "recent_actions: detect repeats and recent errors.",
        "repo_workflow: highlight recent repo updates.",
        "schemas: ensure responses match app structure.",
    ]

    return enforce_context_contract({
        "current_page": page,
        "user": _strip_pii(safe_user),
        "active_project": _strip_pii(project),
        "project_documents": _strip_pii(project_documents),
        "selected_tasks": _strip_pii(selected_tasks),
        "gantt_tasks": _strip_pii(gantt_tasks[:120]),
        "ui_context": ui_context_safe,
        "recent_actions": _strip_pii(events),
        "related_errors": _strip_pii(related_errors),
        "repo_workflow": _strip_pii(repo_workflow),
        "why_this_data": why_this_data,
    })
