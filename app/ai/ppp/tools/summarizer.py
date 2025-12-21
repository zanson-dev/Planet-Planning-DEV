"""Summarization helpers for PPP."""

from __future__ import annotations

from typing import Any


def summarize_project(context: dict[str, Any]) -> str:
    """Create a concise project summary using available context."""
    project = context.get("active_project") or {}
    project_name = project.get("name") or "this project"
    tasks = context.get("gantt_tasks") or []
    selected = context.get("selected_tasks") or []

    total_tasks = len(tasks)
    selected_tasks = len(selected)
    progress = [t.get("progress") for t in tasks if isinstance(t.get("progress"), (int, float))]
    avg_progress = round(sum(progress) / len(progress)) if progress else 0

    summary_parts = [
        f"{project_name} has {total_tasks} gantt tasks.",
        f"Average progress is {avg_progress}%." if total_tasks else "No gantt tasks are listed yet.",
    ]

    if selected_tasks:
        summary_parts.append(f"You have {selected_tasks} selected task(s).")

    return " ".join(summary_parts)
