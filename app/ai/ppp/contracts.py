"""PPP context contracts and backend-mediated payload rules."""

from __future__ import annotations

from typing import Any, Final

from .permissions import ALLOWED_COMMANDS


PPP_CONTEXT_SCHEMA_VERSION: Final[str] = "2026-03-20"
PPP_RESPONSE_SCHEMA_VERSION: Final[str] = "2026-03-20"
PPP_STATUS_SCHEMA_VERSION: Final[str] = "2026-03-20"
<<<<<<< Updated upstream
PPP_BROKER_SCHEMA_VERSION: Final[str] = "2026-03-20"
=======
>>>>>>> Stashed changes
PPP_ALLOWED_TOP_LEVEL_CONTEXT_KEYS: Final[tuple[str, ...]] = (
    "context_contract",
    "current_page",
    "user",
    "active_project",
<<<<<<< Updated upstream
    "project_documents",
=======
>>>>>>> Stashed changes
    "selected_tasks",
    "gantt_tasks",
    "ui_context",
    "recent_actions",
    "related_errors",
    "repo_workflow",
    "why_this_data",
)


def build_context_contract() -> dict[str, Any]:
    """Return the explicit PPP context contract exposed to the agent."""
    return {
        "schema_version": PPP_CONTEXT_SCHEMA_VERSION,
        "backend_mediated": True,
        "local_only": True,
        "read_only_default": True,
        "allowed_top_level_keys": list(PPP_ALLOWED_TOP_LEVEL_CONTEXT_KEYS),
        "allowed_commands": sorted(ALLOWED_COMMANDS),
    }


def enforce_context_contract(payload: dict[str, Any]) -> dict[str, Any]:
    """Return a payload filtered to the approved PPP top-level contract."""
    filtered = {key: payload.get(key) for key in PPP_ALLOWED_TOP_LEVEL_CONTEXT_KEYS if key in payload}
    filtered["context_contract"] = build_context_contract()
    return filtered


def build_response_contract() -> dict[str, Any]:
    """Return the explicit PPP response contract exposed to clients."""
    return {
        "schema_version": PPP_RESPONSE_SCHEMA_VERSION,
        "backend_controlled": True,
        "explainable": True,
        "fields": [
            "message",
            "data_used",
            "why",
            "suggestions",
            "requires_confirmation",
            "command",
            "meta",
            "response_contract",
        ],
    }


def build_status_contract() -> dict[str, Any]:
    """Return the explicit PPP status contract exposed to clients."""
    return {
        "schema_version": PPP_STATUS_SCHEMA_VERSION,
        "backend_controlled": True,
        "local_only": True,
        "fields": [
            "policy",
            "llm",
            "mcp",
            "context7",
<<<<<<< Updated upstream
            "broker",
            "user",
            "operational_state",
            "safe_next_steps",
            "approval_lane",
            "status_contract",
        ],
    }


def build_broker_contract() -> dict[str, Any]:
    """Return the explicit PPP broker/handoff contract exposed to clients."""
    return {
        "schema_version": PPP_BROKER_SCHEMA_VERSION,
        "backend_controlled": True,
        "preview_only": True,
        "fields": [
            "queue",
            "requested_by",
            "command",
            "target_scope",
            "target_count",
            "ready_to_submit",
            "blocked_by",
            "required_approvals",
            "ticket_preview",
            "operator_summary",
            "broker_result",
            "broker_contract",
        ],
    }
=======
            "user",
            "status_contract",
        ],
    }
>>>>>>> Stashed changes
