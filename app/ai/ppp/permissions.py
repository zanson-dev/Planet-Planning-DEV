"""PPP command whitelist and access control."""

from __future__ import annotations

from dataclasses import dataclass


ALLOWED_COMMANDS: set[str] = {
    "suggest_deadline",
    "summarize_project",
    "explain_error",
    "highlight_missing_data",
    "recommend_next_step",
}


@dataclass(frozen=True)
class CommandDecision:
    """Decision payload for a PPP command request."""

    command: str
    allowed: bool
    requires_confirmation: bool
    reason: str


def normalize_command(command: str | None) -> str:
    """Normalize a command string to a safe, lowercase identifier."""
    if not command:
        return ""
    return str(command).strip().lower()


def evaluate_command(command: str | None, *, confirmed: bool) -> CommandDecision:
    """Evaluate whether a command is allowed and whether confirmation is required."""
    normalized = normalize_command(command)
    if not normalized:
        return CommandDecision(
            command="",
            allowed=False,
            requires_confirmation=False,
            reason="No command provided.",
        )
    if normalized not in ALLOWED_COMMANDS:
        return CommandDecision(
            command=normalized,
            allowed=False,
            requires_confirmation=False,
            reason="I'm not allowed to do that yet.",
        )
    if not confirmed:
        return CommandDecision(
            command=normalized,
            allowed=True,
            requires_confirmation=True,
            reason="Confirmation required before any action.",
        )
    return CommandDecision(
        command=normalized,
        allowed=True,
        requires_confirmation=False,
        reason="Command allowed.",
    )
