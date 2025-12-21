"""Diff analysis helpers for PPP."""

from __future__ import annotations

from typing import Any


def diff_dicts(before: dict[str, Any] | None, after: dict[str, Any] | None) -> list[dict[str, Any]]:
    """Return a list of field-level diffs between two dictionaries."""
    before = before or {}
    after = after or {}
    changes: list[dict[str, Any]] = []
    all_keys = set(before.keys()) | set(after.keys())
    for key in sorted(all_keys):
        if before.get(key) == after.get(key):
            continue
        changes.append(
            {
                "field": key,
                "before": before.get(key),
                "after": after.get(key),
            }
        )
    return changes
