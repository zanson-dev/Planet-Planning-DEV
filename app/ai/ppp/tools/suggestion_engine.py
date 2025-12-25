"""Suggestion engine for PPP passive hints."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from ..permissions import ALLOWED_COMMANDS


def _safe_date(value: str | None) -> datetime | None:
    """Parse ISO or YYYY-MM-DD dates safely."""
    if not value:
        return None
    for fmt in ("%Y-%m-%d", "%Y-%m-%dT%H:%M:%S"):
        try:
            return datetime.strptime(value, fmt)
        except Exception:
            continue
    return None


def _gantt_overlaps(tasks: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Detect overlapping gantt tasks on the same assignee."""
    overlaps: list[dict[str, Any]] = []
    normalized = []
    for task in tasks:
        start = _safe_date(task.get("start"))
        end = _safe_date(task.get("end"))
        if not start or not end:
            continue
        normalized.append(
            {
                "task_id": task.get("task_id"),
                "name": task.get("name"),
                "assignee": task.get("assigned_to") or "unassigned",
                "start": start,
                "end": end,
            }
        )
    normalized.sort(key=lambda t: (t["assignee"], t["start"]))
    for i, left in enumerate(normalized):
        for right in normalized[i + 1 : i + 4]:
            if left["assignee"] != right["assignee"]:
                continue
            if right["start"] <= left["end"]:
                overlaps.append(
                    {
                        "left_task_id": left["task_id"],
                        "right_task_id": right["task_id"],
                        "assignee": left["assignee"],
                        "range": f"{left['start'].date()} to {left['end'].date()}",
                    }
                )
    return overlaps[:10]


def _repeated_actions(events: list[dict[str, Any]]) -> tuple[str | None, int]:
    """Return the most repeated action name and count."""
    counts: dict[str, int] = {}
    for event in events:
        payload = event.get("payload") or {}
        action = payload.get("action") or payload.get("event")
        if not action:
            continue
        action_key = str(action)
        counts[action_key] = counts.get(action_key, 0) + 1
    if not counts:
        return None, 0
    action, count = max(counts.items(), key=lambda item: item[1])
    return action, count


def find_suggestions(context: dict[str, Any]) -> list[dict[str, Any]]:
    """Return passive suggestions based on context triggers."""
    suggestions: list[dict[str, Any]] = []
    # TODO: extend triggers for onboarding, tutorials, and feature usage insights.
    ui_context = context.get("ui_context") or {}
    tasks = context.get("gantt_tasks") or []
    recent_actions = context.get("recent_actions") or []
    related_errors = context.get("related_errors") or []
    repo_workflow = context.get("repo_workflow") or {}

    if ui_context.get("validation_errors"):
        suggestions.append(
            {
                "id": "validation_errors",
                "message": "I noticed validation errors on this page. Want help fixing the missing fields?",
                "command": "highlight_missing_data",
                "data_used": {"validation_errors": ui_context.get("validation_errors")},
                "why": "Form errors can block saves or submissions.",
            }
        )

    if isinstance(tasks, list) and len(tasks) == 0:
        suggestions.append(
            {
                "id": "no_tasks",
                "message": "This project has no gantt tasks yet. Want a quick suggested next step?",
                "command": "recommend_next_step",
                "data_used": {"task_count": 0},
                "why": "Projects without tasks often stall without a plan.",
            }
        )

    overlaps = _gantt_overlaps(tasks if isinstance(tasks, list) else [])
    if overlaps:
        suggestions.append(
            {
                "id": "gantt_overlap",
                "message": "I spotted overlapping gantt tasks on the same assignee. Want me to summarize them?",
                "command": "explain_error",
                "data_used": {"overlaps": overlaps},
                "why": "Overlaps can cause schedule conflicts.",
            }
        )

    action_name, count = _repeated_actions(recent_actions if isinstance(recent_actions, list) else [])
    if action_name and count >= 3:
        suggestions.append(
            {
                "id": "repeated_action",
                "message": f"You repeated '{action_name}' several times. Want a quick summary or shortcut?",
                "command": "summarize_project",
                "data_used": {"action": action_name, "count": count},
                "why": "Repeated actions can signal a workflow bottleneck.",
            }
        )

    if related_errors:
        suggestions.append(
            {
                "id": "recent_error",
                "message": "I noticed a recent error. Want me to explain what caused it?",
                "command": "explain_error",
                "data_used": {"error_count": len(related_errors)},
                "why": "Recent errors are easiest to resolve right away.",
            }
        )

    if isinstance(repo_workflow, dict):
        if repo_workflow.get("message"):
            msg = str(repo_workflow.get("message") or "").strip().splitlines()[0]
            suggestions.append(
                {
                    "id": "repo_update",
                    "message": f"New repo update: {msg}. Want a quick next-step check?",
                    "command": "recommend_next_step",
                    "data_used": {"commit": repo_workflow.get("commit"), "message": msg},
                    "why": "Recent updates can benefit from a quick review or follow-up.",
                }
            )
        elif repo_workflow.get("changes"):
            changes = repo_workflow.get("changes") or []
            count = repo_workflow.get("count") or len(changes)
            preview = ", ".join([str(c) for c in changes[:3]])
            summary = f"{count} file(s) changed"
            if preview:
                summary = f"{summary}: {preview}"
            suggestions.append(
                {
                    "id": "repo_fs_update",
                    "message": f"{summary}. Want a quick next-step check?",
                    "command": "recommend_next_step",
                    "data_used": {"changes": changes, "count": count},
                    "why": "Filesystem updates can benefit from a quick review or follow-up.",
                }
            )

    for suggestion in suggestions:
        if suggestion.get("command") not in ALLOWED_COMMANDS:
            suggestion["command"] = "recommend_next_step"

    return suggestions
