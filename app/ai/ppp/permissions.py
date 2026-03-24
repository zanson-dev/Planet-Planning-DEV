"""PPP command whitelist and access control."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Final


COMMAND_REGISTRY: Final[dict[str, dict[str, object]]] = {
    "suggest_deadline": {
        "read_only": True,
        "description": "Suggest a safer deadline using existing project context.",
    },
    "summarize_project": {
        "read_only": True,
        "description": "Summarize current project state from backend-provided context.",
    },
    "explain_error": {
        "read_only": True,
        "description": "Explain an observed validation or runtime error.",
    },
    "highlight_missing_data": {
        "read_only": True,
        "description": "Highlight missing data in the current workflow.",
    },
    "recommend_next_step": {
        "read_only": True,
        "description": "Recommend the next practical step from current context.",
    },
    "analyze_gantt_conflicts": {
        "read_only": True,
        "description": "Analyze scheduling conflicts in gantt/task data.",
    },
    "summarize_recent_activity": {
        "read_only": True,
        "description": "Summarize recent user-visible activity.",
    },
    "explain_validation_failure": {
        "read_only": True,
        "description": "Explain current validation failures in safe terms.",
    },
    "surface_project_risks": {
        "read_only": True,
        "description": "Surface likely project risks from current context.",
    },
    "prepare_project_checklist": {
        "read_only": True,
        "description": "Prepare a project checklist without changing data.",
    },
<<<<<<< Updated upstream
    "review_project_documents": {
        "read_only": True,
        "description": "Review drawings, models, workdocs and approval readiness using backend-provided project document context.",
    },
    "review_current_workflow": {
        "read_only": True,
        "description": "Review the current workflow or tender-like working state using backend-provided page, error and activity context.",
    },
=======
>>>>>>> Stashed changes
    "archive_project": {
        "read_only": False,
        "description": "Example mutating command that must stay confirmation-gated until brokered safely.",
    },
<<<<<<< Updated upstream
    "submit_change_order": {
        "read_only": False,
        "description": "Prepare a brokered change order handoff using backend-provided project and finance context.",
    },
}

ALLOWED_COMMANDS: set[str] = set(COMMAND_REGISTRY)
PROJECT_SCOPE_COMMANDS: Final[set[str]] = {
    "suggest_deadline",
    "analyze_gantt_conflicts",
    "surface_project_risks",
    "prepare_project_checklist",
    "review_project_documents",
    "archive_project",
    "submit_change_order",
=======
>>>>>>> Stashed changes
}

ALLOWED_COMMANDS: set[str] = set(COMMAND_REGISTRY)


@dataclass(frozen=True)
class CommandDecision:
    """Decision payload for a PPP command request."""

    command: str
    allowed: bool
    requires_confirmation: bool
    read_only: bool
    reason: str


def describe_command_policy() -> dict[str, object]:
    """Return a summarized view of the PPP command policy."""
    mutating = sorted(name for name, config in COMMAND_REGISTRY.items() if not bool(config.get("read_only", True)))
    read_only = sorted(name for name, config in COMMAND_REGISTRY.items() if bool(config.get("read_only", True)))
    return {
        "allowed_command_count": len(COMMAND_REGISTRY),
        "read_only_default": True,
        "read_only_commands": read_only,
        "mutating_commands": mutating,
        "mutating_command_count": len(mutating),
        "confirmation_required_for_mutating": True,
    }


<<<<<<< Updated upstream
def describe_command(command: str | None) -> dict[str, object]:
    """Return a safe description for a single PPP command."""
    normalized = normalize_command(command)
    config = COMMAND_REGISTRY.get(normalized) or {}
    return {
        "command": normalized,
        "description": str(config.get("description") or "").strip(),
        "read_only": bool(config.get("read_only", True)),
    }


=======
>>>>>>> Stashed changes
def normalize_command(command: str | None) -> str:
    """Normalize a command string to a safe, lowercase identifier."""
    if not command:
        return ""
    return str(command).strip().lower()


def command_requires_project_scope(command: str | None) -> bool:
    """Return whether a command requires explicit project scope."""
    normalized = normalize_command(command)
    return normalized in PROJECT_SCOPE_COMMANDS


def evaluate_command(command: str | None, *, confirmed: bool) -> CommandDecision:
    """Evaluate whether a command is allowed and whether confirmation is required."""
    normalized = normalize_command(command)
    if not normalized:
        return CommandDecision(
            command="",
            allowed=False,
            requires_confirmation=False,
            read_only=True,
            reason="No command provided.",
        )
    if normalized not in ALLOWED_COMMANDS:
        return CommandDecision(
            command=normalized,
            allowed=False,
            requires_confirmation=False,
            read_only=True,
            reason="I'm not allowed to do that yet.",
        )

    config = COMMAND_REGISTRY.get(normalized) or {}
    read_only = bool(config.get("read_only", True))

    if read_only:
        return CommandDecision(
            command=normalized,
            allowed=True,
            requires_confirmation=False,
            read_only=True,
            reason="Read-only command allowed.",
        )

    if not confirmed:
        return CommandDecision(
            command=normalized,
            allowed=True,
            requires_confirmation=True,
            read_only=False,
            reason="I can prepare that action, but I need your confirmation and backend authorization before anything is changed.",
        )

    return CommandDecision(
        command=normalized,
        allowed=True,
        requires_confirmation=False,
        read_only=False,
        reason="Mutating command confirmed, pending backend authorization.",
    )
