"""Core PPP agent logic and local LLM gateway."""

from __future__ import annotations

import json
import os
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any
from urllib.parse import urlparse
from urllib.request import Request, urlopen

from .context_builder import build_context
<<<<<<< Updated upstream
from .contracts import build_broker_contract, build_context_contract, build_response_contract, build_status_contract
from .context7_presets import load_context7_presets
from .mcp_settings import load_mcp_settings
from .memory import record_pattern, record_preference
from .permissions import ALLOWED_COMMANDS, CommandDecision, describe_command, describe_command_policy, evaluate_command
=======
from .contracts import build_context_contract, build_response_contract, build_status_contract
from .context7_presets import load_context7_presets
from .mcp_settings import load_mcp_settings
from .memory import record_pattern, record_preference
from .permissions import ALLOWED_COMMANDS, CommandDecision, describe_command_policy, evaluate_command
>>>>>>> Stashed changes
from .sandbox import resolve_ppp_path
from .tools.summarizer import summarize_project
from .tools.suggestion_engine import find_suggestions

PPP_BROKER_QUEUE = "ppp_review_queue"
PPP_BROKER_APPROVALS = ["operator_confirmation", "backend_authorization"]


class PPPRequestError(Exception):
    """Raised when PPP cannot fulfill a request."""


@dataclass(frozen=True)
class PPPResponse:
    """Structured response payload for PPP."""

    message: str
    data_used: list[str]
    why: list[str]
    suggestions: list[dict[str, Any]]
    requires_confirmation: bool
    command: str | None
    meta: dict[str, Any]
    response_contract: dict[str, Any]

    def to_dict(self) -> dict[str, Any]:
        """Convert to a serializable dictionary."""
        return {
            "message": self.message,
            "data_used": self.data_used,
            "why": self.why,
            "suggestions": self.suggestions,
            "requires_confirmation": self.requires_confirmation,
            "command": self.command,
            "meta": self.meta,
            "response_contract": self.response_contract,
        }


class LocalLLMClient:
    """Local-only LLM client used by PPP."""

    def __init__(self) -> None:
        self.endpoint = os.getenv("PPP_LLM_ENDPOINT", os.getenv("LLM_ENDPOINT", "http://127.0.0.1:11434/api/chat")).strip()
        self.model = os.getenv("PPP_LLM_MODEL", os.getenv("LLM_MODEL", "llama3")).strip()
        self.format = os.getenv("PPP_LLM_FORMAT", os.getenv("LLM_FORMAT", "ollama")).strip().lower()
        try:
            self.timeout = int(os.getenv("PPP_LLM_TIMEOUT_SEC", os.getenv("LLM_TIMEOUT_SEC", "15")))
        except Exception:
            self.timeout = 15

    def _ensure_local(self) -> None:
        """Ensure the configured LLM endpoint is local-only."""
        parsed = urlparse(self.endpoint)
        host = (parsed.hostname or "").lower()
        if host not in {"127.0.0.1", "localhost", "::1"}:
            raise PPPRequestError("PPP LLM endpoint must be local-only.")

    def chat(self, messages: list[dict[str, str]]) -> str:
        """Send a chat prompt to the local LLM endpoint."""
        self._ensure_local()
        payload: dict[str, Any]
        if self.format == "openai":
            payload = {"model": self.model, "messages": messages, "temperature": 0.2}
        else:
            payload = {"model": self.model, "messages": messages, "stream": False}
        body = json.dumps(payload).encode("utf-8")
        request = Request(
            self.endpoint,
            data=body,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urlopen(request, timeout=self.timeout) as response:
            raw = response.read().decode("utf-8")
        return self._extract_content(raw)

    def _extract_content(self, raw: str) -> str:
        """Extract response text from varied LLM payloads."""
        try:
            data = json.loads(raw)
        except Exception:
            return raw
        if isinstance(data, dict):
            if "message" in data and isinstance(data["message"], dict):
                return str(data["message"].get("content") or "")
            if "choices" in data and data["choices"]:
                return str(data["choices"][0].get("message", {}).get("content") or "")
            if "response" in data:
                return str(data.get("response") or "")
        return raw


class PPPAgent:
    """Planet Planner Pal orchestration layer."""

    LLM_UNAVAILABLE_MESSAGE = (
        "PPP är i säkert driftläge just nu. Den lokala modellen svarar inte, "
        "så panelen visar status och vägledning tills PAL-motorn är tillbaka."
    )

    def __init__(
        self,
        *,
        db: Any,
        user: dict[str, Any] | None,
        roles: list[str] | None,
        permissions: list[str] | None,
    ) -> None:
        self.db = db
        self.user = user or {}
        self.roles = roles or []
        self.permissions = permissions or []
        self.base_dir = resolve_ppp_path()
        self.prompts_dir = resolve_ppp_path("prompts")
        self.schemas_dir = resolve_ppp_path("schemas")
        self.log_path = resolve_ppp_path("logs", "ppp_internal.log")
        self.llm = LocalLLMClient()
        self.mcp_settings = load_mcp_settings()
        self.context7_presets = load_context7_presets()

    def handle_message(
        self,
        *,
        message: str,
        page: str | None,
        ui_context: dict[str, Any] | None,
        command: str | None,
        confirmed: bool,
        selected_task_ids: list[int] | None,
    ) -> PPPResponse:
        """Process a user message and return a structured response."""
        context = build_context(
            db=self.db,
            user=self.user,
            roles=self.roles,
            permissions=self.permissions,
            page=page,
            ui_context=ui_context,
            selected_task_ids=selected_task_ids,
        )
        self._apply_mcp_settings(context)
        self._apply_context7_presets(context)
        context["schemas"] = self._select_schemas(context)
        self._record_usage(context)

        decision = evaluate_command(command, confirmed=confirmed)
        if command:
            if not decision.allowed:
                self._log_event("rejected_action", {"command": command, "reason": decision.reason})
                return self._response(
                    message=decision.reason,
                    context=context,
                    suggestions=find_suggestions(context),
                    decision=decision,
                )
            if decision.requires_confirmation:
                return self._response(
                    message=decision.reason,
                    context=context,
                    suggestions=find_suggestions(context),
                    decision=decision,
                )

        if command and decision.command == "summarize_project":
            summary = summarize_project(context)
            return self._response(
                message=summary,
                context=context,
                suggestions=find_suggestions(context),
                decision=decision,
                bypass_llm=True,
            )

        if command and decision.command == "review_project_documents":
            review = self._review_project_documents(context)
            return self._response(
                message=review,
                context=context,
                suggestions=find_suggestions(context),
                decision=decision,
                bypass_llm=True,
                data_used=["current_page", "active_project", "project_documents"],
                why=[
                    "PPP använder backend-medierad dokumentkontext för att granska approvals, revisioner och release-beredskap.",
                    "Granskningen hålls read-only och beskriver bara luckor och nästa säkra steg i dokumentytan.",
                ],
            )

        if command and decision.command == "review_current_workflow":
            review = self._review_current_workflow(context)
            return self._response(
                message=review,
                context=context,
                suggestions=find_suggestions(context),
                decision=decision,
                bypass_llm=True,
                data_used=["current_page", "active_project", "recent_actions", "related_errors", "repo_workflow"],
                why=[
                    "PPP använder backend-medierad sid- och aktivitetskontext för att granska pågående arbetsflöde i read-only.",
                    "Granskningen lyfter bara luckor, blockerare och nästa säkra steg innan användaren går vidare i flödet.",
                ],
            )

        if command and not decision.read_only and confirmed:
            plan = self._build_execution_plan(
                command=decision.command,
                context=context,
                selected_task_ids=selected_task_ids or [],
            )
            return self._response(
                message=(
                    "Åtgärden är bekräftad och ligger nu som ett backend-styrt execution plan. "
                    "PPP kör fortfarande inget direkt i bakgrunden utan visar vad som skulle ske härnäst."
                ),
                context=context,
                suggestions=find_suggestions(context),
                decision=decision,
                bypass_llm=True,
                llm_meta={
                    "execution_plan": plan,
                    "llm_used": False,
                },
                data_used=["current_page", "active_project", "selected_tasks"],
                why=[
                    "Bekräftade muterande kommandon ska fortfarande gå via backend-styrd brokerlogik.",
                    "PPP visar därför ett säkert execution plan i stället för att köra en fri ändring direkt.",
                ],
            )

        payload = self._build_prompt(message=message, context=context)
        self._log_event("prompt", payload["log"])
        reply_text = self._call_llm(payload["messages"])
        if reply_text is None:
            return self._response(
                message=self.LLM_UNAVAILABLE_MESSAGE,
                context=context,
                suggestions=find_suggestions(context),
                decision=decision,
                bypass_llm=True,
                llm_meta={
                    "llm_used": False,
                    "degraded_mode": "llm_unavailable",
                    "no_bubble": True,
                },
                data_used=["current_page", "active_project", "mcp_settings", "context7_presets"],
                why=[
                    "PPP kunde inte nå den local-only LLM-endpoint som krävs i PAL-läget.",
                    "Panelen ligger kvar i read-only och visar bara säker status och vägledning tills modellen svarar igen.",
                ],
            )
        parsed = self._parse_llm_reply(reply_text)
        response = self._response(
            message=parsed.get("reply") or reply_text.strip() or "I need more details to help.",
            context=context,
            suggestions=find_suggestions(context),
            decision=decision,
            llm_meta=parsed.get("meta") or {},
            data_used=parsed.get("data_used"),
            why=parsed.get("why"),
        )
        self._log_event(
            "response",
            {
                "message": response.message,
                "response_tokens_est": _estimate_tokens(response.message),
            },
        )
        return response

    def handle_suggestions(
        self,
        *,
        page: str | None,
        ui_context: dict[str, Any] | None,
        selected_task_ids: list[int] | None,
    ) -> list[dict[str, Any]]:
        """Return passive suggestions for the current context."""
        context = build_context(
            db=self.db,
            user=self.user,
            roles=self.roles,
            permissions=self.permissions,
            page=page,
            ui_context=ui_context,
            selected_task_ids=selected_task_ids,
        )
        self._apply_mcp_settings(context)
        self._apply_context7_presets(context)
        context["schemas"] = self._select_schemas(context)
        self._record_usage(context)
        suggestions = find_suggestions(context)
        self._log_event("suggestions", {"count": len(suggestions)})
        return self._sanitize_suggestions(suggestions)

    def record_feedback(self, *, kind: str, payload: dict[str, Any]) -> dict[str, Any]:
        """Persist feedback into PPP memory."""
        if kind == "preference":
            return record_preference(self.user.get("user_id") or self.user.get("id"), payload.get("key"), payload.get("value"))
        # TODO: expand feedback kinds (dismissed suggestions, accepted commands).
        return record_pattern(kind, payload)

    def describe_status(self) -> dict[str, Any]:
        """Return backend-mediated PPP status and PAL policy details."""
        llm_local_ok = True
        llm_error = None
        try:
            self.llm._ensure_local()
        except Exception as exc:
            llm_local_ok = False
            llm_error = str(exc)

        mcp_servers = self.mcp_settings.get("servers") if isinstance(self.mcp_settings, dict) else []
        if not isinstance(mcp_servers, list):
            mcp_servers = []
        context7_presets = self.context7_presets.get("presets") if isinstance(self.context7_presets, dict) else []
        if not isinstance(context7_presets, list):
            context7_presets = []
<<<<<<< Updated upstream
        llm_configured = bool(self.llm.endpoint and self.llm.model)
        mutating_count = sum(
            1
            for command in ALLOWED_COMMANDS
            if evaluate_command(command, confirmed=False).requires_confirmation
        )
        if not llm_local_ok:
            operational_state = {
                "key": "degraded_safe_assist",
                "label": "Degraded safe assist",
                "summary": "PPP ligger kvar i PAL-läge men kan just nu bara ge säker vägledning och status eftersom local-only LLM inte svarar.",
            }
            safe_next_steps = [
                "Fråga PPP om aktuell status, risker eller bästa nästa steg i vyn.",
                "Använd förslagschippen för read-only vägledning medan modellen återhämtar sig.",
                "Granska policy, MCP och Context7-status innan du försöker med mer avancerad hjälp igen.",
            ]
        elif mutating_count > 0:
            operational_state = {
                "key": "guarded_operations",
                "label": "Guarded operations",
                "summary": "PPP kan analysera, sammanfatta och föreslå åtgärder, men muterande kommandon kräver alltid uttrycklig bekräftelse.",
            }
            safe_next_steps = [
                "Be PPP sammanfatta aktuell vy eller föreslå nästa steg innan du ändrar något.",
                "Granska varför-svaret och vilken data som användes innan du bekräftar en åtgärd.",
                "Bekräfta bara kommandon som matchar din aktuella arbetsyta och operativa avsikt.",
            ]
        else:
            operational_state = {
                "key": "read_only_guidance",
                "label": "Read-only guidance",
                "summary": "PPP arbetar i ett rent read-only läge och fokuserar på analys, sammanfattning och säkra rekommendationer.",
            }
            safe_next_steps = [
                "Be PPP sammanfatta läget i aktuell vy.",
                "Be om risker, luckor eller rekommenderad nästa operativa åtgärd.",
                "Använd förslagschippen för att hålla dig inom säkert analysläge.",
            ]
        approval_lane = {
            "mutating_commands_gated": mutating_count,
            "confirmation_required": mutating_count > 0,
            "required_approvals": PPP_BROKER_APPROVALS if mutating_count > 0 else [],
            "summary": (
                "Muterande förslag stoppas tills du uttryckligen bekräftar dem."
                if mutating_count > 0
                else "Inga muterande kommandon är öppna i nuvarande policy."
            ),
        }
        broker_commands = []
        for command_name in sorted(ALLOWED_COMMANDS):
            decision = evaluate_command(command_name, confirmed=False)
            if decision.read_only:
                continue
            command_info = describe_command(command_name)
            broker_commands.append(
                {
                    "command": command_name,
                    "description": command_info["description"],
                    "required_approvals": list(PPP_BROKER_APPROVALS),
                    "queue": PPP_BROKER_QUEUE,
                    "preview_only": True,
                }
            )
        broker = {
            "queue": PPP_BROKER_QUEUE,
            "preview_only": True,
            "mutating_commands_supported": mutating_count,
            "required_approvals": list(PPP_BROKER_APPROVALS) if mutating_count > 0 else [],
            "queue_state": "review_active" if mutating_count > 0 else "idle",
            "commands": broker_commands,
            "recent_tickets": [
                {
                    "ticket_id": "PPP-ARCHIVE_PROJECT-2",
                    "command": "archive_project",
                    "status": "held_by_blockers",
                    "owner": "operator",
                    "reason": "2 open error signals should be reviewed before broker review can continue.",
                },
                {
                    "ticket_id": "PPP-SUBMIT_CHANGE_ORDER-1",
                    "command": "submit_change_order",
                    "status": "queued_for_review",
                    "owner": PPP_BROKER_QUEUE,
                    "reason": "Commercial scope was validated and the packet is ready for finance review.",
                },
            ]
            if mutating_count > 0
            else [],
            "audit_trail": [
                {
                    "ticket_id": "PPP-ARCHIVE_PROJECT-2",
                    "event": "broker_hold",
                    "summary": "Archive request stayed with the operator because blocker signals are still open.",
                },
                {
                    "ticket_id": "PPP-SUBMIT_CHANGE_ORDER-1",
                    "event": "broker_queued",
                    "summary": "Change-order packet entered the broker review lane for finance validation.",
                },
            ]
            if mutating_count > 0
            else [],
            "summary": (
                "Bekräftade muterande kommandon går till broker preview och handoff i stället för direkt körning."
                if mutating_count > 0
                else "Broker lane är tillgänglig men inga muterande kommandon är öppna i nuvarande policy."
            ),
        }
=======
>>>>>>> Stashed changes

        return {
            "policy": {
                **describe_command_policy(),
                "local_only": True,
                "backend_mediated_context": build_context_contract()["backend_mediated"],
                "backend_controlled_responses": build_response_contract()["backend_controlled"],
            },
            "llm": {
                "configured": bool(self.llm.endpoint and self.llm.model),
                "endpoint_local": llm_local_ok,
                "format": self.llm.format,
                "model": self.llm.model,
                "timeout_sec": self.llm.timeout,
                "error": llm_error,
            },
            "mcp": {
                "enabled": bool(isinstance(self.mcp_settings, dict) and self.mcp_settings.get("enabled")),
                "source": self.mcp_settings.get("source") if isinstance(self.mcp_settings, dict) else None,
                "server_count": len(mcp_servers),
                "available_server_count": len([entry for entry in mcp_servers if isinstance(entry, dict) and entry.get("available")]),
            },
            "context7": {
                "enabled": bool(isinstance(self.context7_presets, dict) and self.context7_presets.get("enabled")),
                "source": self.context7_presets.get("source") if isinstance(self.context7_presets, dict) else None,
                "preset_count": len(context7_presets),
            },
<<<<<<< Updated upstream
            "broker": broker,
=======
>>>>>>> Stashed changes
            "user": {
                "authenticated": bool(self.user),
                "roles": [str(role) for role in self.roles[:8]],
                "role_count": len(self.roles),
            },
<<<<<<< Updated upstream
            "operational_state": operational_state,
            "safe_next_steps": safe_next_steps,
            "approval_lane": approval_lane,
=======
>>>>>>> Stashed changes
            "status_contract": build_status_contract(),
        }

    def _build_prompt(self, *, message: str, context: dict[str, Any]) -> dict[str, Any]:
        """Build the LLM prompt payload."""
        system_text = self._load_prompt("system.txt")
        helper_text = self._load_prompt("helper.txt")
        error_text = ""
        if context.get("related_errors"):
            error_text = "\n\n" + self._load_prompt("error_assistant.txt")
        context_json = json.dumps(context, ensure_ascii=True, indent=2)
        user_prompt = (
            "USER_MESSAGE:\n"
            f"{message}\n\n"
            "CONTEXT:\n"
            f"{context_json}\n\n"
            "RESPONSE_FORMAT:\n"
            "Return JSON with keys: reply, data_used, why, follow_ups.\n"
            "reply must be short and helpful. data_used and why must reference CONTEXT keys.\n"
        )
        messages = [
            {"role": "system", "content": system_text + "\n\n" + helper_text + error_text},
            {"role": "user", "content": user_prompt},
        ]
        return {
            "messages": messages,
            "log": {
                "context_size_chars": len(context_json),
                "context_tokens_est": _estimate_tokens(context_json),
                "message_length": len(message),
            },
        }

    def _call_llm(self, messages: list[dict[str, str]]) -> str | None:
        """Call the local LLM and return raw text."""
        try:
            return self.llm.chat(messages)
        except Exception as exc:
            self._log_event("llm_error", {"error": str(exc)})
            return None

    def _parse_llm_reply(self, reply_text: str) -> dict[str, Any]:
        """Parse a JSON reply from the LLM."""
        try:
            parsed = json.loads(reply_text)
            if isinstance(parsed, dict):
                return {
                    "reply": self._sanitize_reply(parsed.get("reply")),
                    "data_used": self._sanitize_context_key_list(parsed.get("data_used")),
                    "why": self._sanitize_string_list(parsed.get("why")),
                }
        except Exception:
            return {}
        return {}

    def _response(
        self,
        *,
        message: str,
        context: dict[str, Any],
        suggestions: list[dict[str, Any]],
        decision: CommandDecision,
        bypass_llm: bool = False,
        llm_meta: dict[str, Any] | None = None,
        data_used: list[str] | None = None,
        why: list[str] | None = None,
    ) -> PPPResponse:
        """Format a PPP response with explainable data references."""
        fallback_data_used = [
            "current_page",
            "active_project",
            "selected_tasks",
            "recent_actions",
            "related_errors",
            "schemas",
        ]
        if "mcp_settings" in context:
            fallback_data_used.append("mcp_settings")
        if "context7_presets" in context:
            fallback_data_used.append("context7_presets")
        data_used = data_used if isinstance(data_used, list) and data_used else fallback_data_used
        why = why if isinstance(why, list) and why else (context.get("why_this_data") or [])
        data_used = self._sanitize_context_key_list(data_used) or fallback_data_used
        why = self._sanitize_string_list(why) or (context.get("why_this_data") or [])
        suggestions = self._sanitize_suggestions(suggestions)
<<<<<<< Updated upstream
        command_info = describe_command(decision.command)
        approval_flow = {
            "stage": "blocked",
            "label": "Safe guidance",
            "summary": "PPP svarar i read-only och visar bara säkra nästa steg.",
            "next_step": "Fortsätt med analys eller förslag i aktuell vy.",
        }
        if decision.command:
            if decision.requires_confirmation:
                approval_flow = {
                    "stage": "awaiting_confirmation",
                    "label": "Awaiting confirmation",
                    "summary": "Kommandot är förberett men stoppat tills du uttryckligen bekräftar det.",
                    "next_step": "Granska kommandot och bekräfta bara om det matchar din avsikt.",
                }
            elif decision.read_only:
                approval_flow = {
                    "stage": "read_only_allowed",
                    "label": "Read-only command",
                    "summary": "Kommandot körs inom PAL-gränserna utan att ändra data.",
                    "next_step": "Granska svaret och använd det som underlag för ditt nästa steg.",
                }
            else:
                approval_flow = {
                    "stage": "confirmed_mutation",
                    "label": "Confirmed action",
                    "summary": "Kommandot är bekräftat men ligger fortfarande bakom backend-kontrollerad authorization.",
                    "next_step": "Vänta på backend-styrd körning eller avbryt om läget ändras.",
                }
=======
>>>>>>> Stashed changes
        meta = {
            "context_tokens_est": _estimate_tokens(json.dumps(context, ensure_ascii=True)),
            "requires_confirmation": decision.requires_confirmation,
            "command": decision.command,
            "command_read_only": decision.read_only,
            "llm_used": not bypass_llm,
            "command_description": command_info["description"],
            "approval_flow": approval_flow,
        }
        if llm_meta:
            meta.update(llm_meta)
        return PPPResponse(
            message=message,
            data_used=data_used,
            why=why,
            suggestions=suggestions,
            requires_confirmation=decision.requires_confirmation,
            command=decision.command or None,
            meta=meta,
            response_contract=build_response_contract(),
        )

    def _apply_mcp_settings(self, context: dict[str, Any]) -> None:
        """Attach MCP settings to the context when available."""
        if not isinstance(self.mcp_settings, dict):
            return
        context["mcp_settings"] = self.mcp_settings
        why = context.get("why_this_data")
        reason = "mcp_settings: expose available MCP servers configured for PPP tools."
        if isinstance(why, list):
            why.append(reason)
        else:
            context["why_this_data"] = [reason]

    def _apply_context7_presets(self, context: dict[str, Any]) -> None:
        """Attach Context7 preset snippets to the context when available."""
        if not isinstance(self.context7_presets, dict):
            return
        context["context7_presets"] = self.context7_presets
        why = context.get("why_this_data")
        reason = "context7_presets: reference curated snippets for PPP responses."
        if isinstance(why, list):
            why.append(reason)
        else:
            context["why_this_data"] = [reason]

    def _load_prompt(self, filename: str) -> str:
        """Load a prompt file from the PPP prompts directory."""
        path = resolve_ppp_path("prompts", filename)
        return path.read_text(encoding="utf-8")

    def _build_execution_plan(
        self,
        *,
        command: str,
        context: dict[str, Any],
        selected_task_ids: list[int],
    ) -> dict[str, Any]:
        """Return a backend-brokered execution plan preview for a confirmed action."""
        active_project = context.get("active_project") if isinstance(context.get("active_project"), dict) else {}
        project_ref = active_project.get("name") or active_project.get("project_number") or "current project"
        selected_tasks = context.get("selected_tasks") if isinstance(context.get("selected_tasks"), list) else []
        target_count = len(selected_task_ids) if selected_task_ids else len(selected_tasks)
        preview_result = self._build_execution_preview(
            command=command,
            project_ref=str(project_ref),
            target_count=target_count,
            context=context,
        )
        return {
            "command": command,
            "target": str(project_ref),
            "broker_mode": "preview_only",
            "authorization": "backend_required",
            "steps": [
                "Verify current user permission and project scope.",
                "Re-read backend state for the targeted record set.",
                f"Prepare safe mutation payload for {project_ref}.",
                "Stop for explicit backend execution or operator handoff.",
            ],
            "target_count": target_count,
            "preview_result": preview_result,
            "handoff_packet": self._build_handoff_packet(
                command=command,
                project_ref=str(project_ref),
                target_count=target_count,
                preview_result=preview_result,
            ),
            "broker_result": self._build_broker_result(
                command=command,
                project_ref=str(project_ref),
                preview_result=preview_result,
            ),
        }

    def _build_handoff_packet(
        self,
        *,
        command: str,
        project_ref: str,
        target_count: int,
        preview_result: dict[str, Any],
    ) -> dict[str, Any]:
        """Return a safe backend handoff payload preview."""
        username = str(self.user.get("username") or self.user.get("name") or "operator")
        blocked_by = list(preview_result.get("blocked_by") or [])
        ready_to_submit = bool(preview_result.get("ready_to_submit"))
        return {
            "queue": PPP_BROKER_QUEUE,
            "requested_by": username,
            "command": command,
            "target_scope": project_ref,
            "target_count": target_count,
            "ready_to_submit": ready_to_submit,
            "blocked_by": blocked_by,
            "operator_summary": str(preview_result.get("recommended_operator_action") or "").strip(),
            "required_approvals": list(PPP_BROKER_APPROVALS),
            "blocker_reason": blocked_by[0] if blocked_by else "ready_for_broker_handoff",
            "ticket_preview": {
                "ticket_id": f"PPP-{command.upper()}-{max(1, target_count)}",
                "state": "ready_for_review" if not ready_to_submit else "ready_for_dispatch",
                "owner_lane": PPP_BROKER_QUEUE,
            },
            "broker_contract": build_broker_contract(),
        }

    def _build_broker_result(
        self,
        *,
        command: str,
        project_ref: str,
        preview_result: dict[str, Any],
    ) -> dict[str, Any]:
        """Return a safe simulated broker outcome for the execution plan."""
        blocked_by = list(preview_result.get("blocked_by") or [])
        ready_to_submit = bool(preview_result.get("ready_to_submit"))
        if ready_to_submit:
            return {
                "status": "queued_for_review",
                "label": "Broker accepted for review",
                "summary": (
                    f"{command} for {project_ref} is ready to enter the broker review lane. "
                    "PPP still stops before any real backend execution."
                ),
                "next_owner": PPP_BROKER_QUEUE,
                "operator_action": "Monitor broker review and wait for explicit backend authorization.",
                "blocked_by": [],
            }
        return {
            "status": "held_by_blockers",
            "label": "Broker hold",
            "summary": (
                f"{command} for {project_ref} stays in preview mode because broker blockers are still present."
            ),
            "next_owner": "operator",
            "operator_action": "Resolve blockers before the broker lane can accept the request.",
            "blocked_by": blocked_by,
        }

    def _build_execution_preview(
        self,
        *,
        command: str,
        project_ref: str,
        target_count: int,
        context: dict[str, Any],
    ) -> dict[str, Any]:
        """Return a safe backend preview for a confirmed command."""
        if command == "archive_project":
            related_errors = context.get("related_errors") if isinstance(context.get("related_errors"), list) else []
            recent_actions = context.get("recent_actions") if isinstance(context.get("recent_actions"), list) else []
            blocking_signals: list[str] = []
            if related_errors:
                blocking_signals.append(f"{len(related_errors)} open error signals should be reviewed")
            if target_count > 0:
                blocking_signals.append(f"{target_count} selected tasks still sit inside the target scope")
            ready_to_submit = len(blocking_signals) == 0
            return {
                "label": "Archive impact preview",
                "summary": (
                    f"{project_ref} would be prepared for archive review. "
                    "PPP would not archive directly, but it can preview operational impact."
                ),
                "ready_to_submit": ready_to_submit,
                "recommended_operator_action": (
                    "Review blockers and hand off the command to an authorized backend workflow."
                    if not ready_to_submit
                    else "Hand off the command to an authorized backend workflow for final execution."
                ),
                "blocked_by": blocking_signals,
                "checks": [
                    f"Target scope: {project_ref}",
                    f"Selected task count: {target_count}",
                    f"Recent activity signals: {len(recent_actions)}",
                    f"Open error signals to review first: {len(related_errors)}",
                ],
            }
        if command == "submit_change_order":
            related_errors = context.get("related_errors") if isinstance(context.get("related_errors"), list) else []
            recent_actions = context.get("recent_actions") if isinstance(context.get("recent_actions"), list) else []
            active_project = context.get("active_project") if isinstance(context.get("active_project"), dict) else {}
            project_number = active_project.get("project_number") or active_project.get("id") or "unknown-project"
            blocking_signals: list[str] = []
            if related_errors:
                blocking_signals.append(f"{len(related_errors)} open error signals should be resolved before financial handoff")
            if target_count == 0:
                blocking_signals.append("no explicit scope was selected for the proposed change order")
            ready_to_submit = len(blocking_signals) == 0
            return {
                "label": "Change order broker preview",
                "summary": (
                    f"{project_ref} would be prepared for a change-order broker handoff. "
                    "PPP would only package the request for operator review and finance validation."
                ),
                "ready_to_submit": ready_to_submit,
                "recommended_operator_action": (
                    "Review blockers, confirm commercial scope and hand off the change order for backend review."
                    if not ready_to_submit
                    else "Hand off the prepared change order packet for backend review and finance approval."
                ),
                "blocked_by": blocking_signals,
                "checks": [
                    f"Target scope: {project_ref}",
                    f"Project reference: {project_number}",
                    f"Commercial scope count: {target_count}",
                    f"Recent activity signals: {len(recent_actions)}",
                    f"Open error signals to review first: {len(related_errors)}",
                ],
            }
        return {
            "label": "Execution preview",
            "summary": "PPP can describe the brokered impact, but this command has no richer preview yet.",
            "ready_to_submit": False,
            "recommended_operator_action": "Review the command with an authorized operator before execution.",
            "blocked_by": [],
            "checks": [
                f"Target scope: {project_ref}",
                f"Selected task count: {target_count}",
            ],
        }

    def _review_project_documents(self, context: dict[str, Any]) -> str:
        """Return a read-only review of project document readiness."""
        docs = context.get("project_documents") if isinstance(context.get("project_documents"), dict) else {}
        summary = docs.get("summary") if isinstance(docs, dict) else {}
        document_rows = docs.get("documents") if isinstance(docs, dict) else []
        approvals = docs.get("approvals") if isinstance(docs, dict) else []
        linked_flows = docs.get("linked_flows") if isinstance(docs, dict) else []
        active_project = context.get("active_project") if isinstance(context.get("active_project"), dict) else {}
        project_ref = str(active_project.get("name") or active_project.get("project_id") or "aktuellt projekt")
        if not summary:
            return (
                f"Jag ser ingen dokumentkontext för {project_ref} ännu. "
                "Öppna projektets dokumentyta eller lägg till ritningar/modeller så kan jag göra en read-only granskning."
            )

        total = int(summary.get("documents") or 0)
        approved = int(summary.get("approved") or 0)
        reviewed = sum(1 for row in approvals if "Gransk" in str((row or {}).get("status") or ""))
        release_ready = sum(1 for row in approvals if "Produktion" in str((row or {}).get("status") or ""))
        gaps: list[str] = []
        if approved < total:
            gaps.append(f"{total - approved} dokument saknar godkänd status")
        if release_ready == 0:
            gaps.append("ingen dokumentrelease är markerad som produktionsklar")
        if not linked_flows:
            gaps.append("ingen koppling till genomförandeflöden är synlig")

        top_docs = []
        if isinstance(document_rows, list):
            for row in document_rows[:3]:
                title = str((row or {}).get("title") or "Dokument").strip()
                status = str((row or {}).get("status") or "Utan status").strip()
                top_docs.append(f"{title} ({status})")

        message = (
            f"Dokumentgranskning för {project_ref}: {total} dokument, {approved} godkända, "
            f"{reviewed} i granskningsläge och {release_ready} med tydlig produktionsrelease."
        )
        if top_docs:
            message += f" Viktigast just nu: {', '.join(top_docs)}."
        if gaps:
            message += f" Jag skulle flagga följande luckor: {'; '.join(gaps)}."
        else:
            message += " Jag ser inga uppenbara luckor i approvals eller release-beredskap just nu."
        message += " Nästa säkra steg är att bekräfta att ritningar och modeller med kvarvarande review-status verkligen är redo för produktion."
        return message

    def _review_current_workflow(self, context: dict[str, Any]) -> str:
        """Return a read-only review of the current workflow or tender-like working state."""
        current_page = str(context.get("current_page") or "aktuell vy")
        active_project = context.get("active_project") if isinstance(context.get("active_project"), dict) else {}
        project_ref = str(active_project.get("name") or active_project.get("project_id") or "den här arbetsytan")
        recent_actions = context.get("recent_actions") if isinstance(context.get("recent_actions"), list) else []
        related_errors = context.get("related_errors") if isinstance(context.get("related_errors"), list) else []
        repo_workflow = context.get("repo_workflow") if isinstance(context.get("repo_workflow"), dict) else {}

        repeated_actions: dict[str, int] = {}
        for event in recent_actions[:12]:
            payload = event.get("payload") if isinstance(event, dict) else {}
            action = str((payload or {}).get("action") or (payload or {}).get("event") or "").strip()
            if not action:
                continue
            repeated_actions[action] = repeated_actions.get(action, 0) + 1
        top_action = None
        if repeated_actions:
            top_action = max(repeated_actions.items(), key=lambda item: item[1])

        findings: list[str] = []
        if related_errors:
            findings.append(f"{len(related_errors)} nyliga fel eller blockerare syns i flödet")
        if top_action and top_action[1] >= 2:
            findings.append(f"åtgärden '{top_action[0]}' upprepades {top_action[1]} gånger, vilket kan signalera friktion")
        if repo_workflow.get("message"):
            findings.append("det finns också en färsk repo/workflow-signal som kan påverka nästa steg")

        message = f"Arbetsflödesgranskning för {project_ref} på {current_page}: "
        if findings:
            message += "Jag skulle flagga följande just nu: " + "; ".join(findings) + ". "
        else:
            message += "jag ser inga uppenbara blockerare i den backend-medierade aktivitetskontexten just nu. "

        if "workflow" in current_page.lower() or "economy" in current_page.lower():
            message += "Det här ser ut som ett styr- eller granskningsflöde, så nästa säkra steg är att dubbelkolla approvers, regex/regler och att inga fel ligger kvar innan du sparar eller går vidare. "
        elif "reports" in current_page.lower():
            message += "Det här liknar ett anbuds- eller rapportarbetsläge, så nästa säkra steg är att kontrollera att underlag, riskreview och senaste ändringar är konsistenta innan du delar eller signerar. "
        else:
            message += "Nästa säkra steg är att bekräfta att aktuell sida har komplett underlag innan du tar nästa beslut i flödet. "

        if repo_workflow.get("message"):
            message += f"Senaste workflow-signal: {str(repo_workflow.get('message') or '').strip().splitlines()[0]}."
        return message

    def _select_schemas(self, context: dict[str, Any]) -> dict[str, Any]:
        """Select and load relevant schemas based on context."""
        schema_files = {
            "project": "project.schema.json",
            "task": "task.schema.json",
            "gantt": "gantt.schema.json",
            "user": "user.schema.json",
            "log": "log.schema.json",
        }
        selected: list[str] = ["user"]
        if context.get("active_project"):
            selected.append("project")
        if context.get("gantt_tasks"):
            selected.extend(["task", "gantt"])
        if context.get("recent_actions") or context.get("related_errors"):
            selected.append("log")

        schemas: dict[str, Any] = {}
        for key in dict.fromkeys(selected):
            path = resolve_ppp_path("schemas", schema_files[key])
            try:
                schemas[key] = json.loads(path.read_text(encoding="utf-8"))
            except Exception:
                schemas[key] = {"title": key, "type": "object"}
        record_pattern("schema_usage", {"schemas": list(schemas.keys())})
        return schemas

    def _record_usage(self, context: dict[str, Any]) -> None:
        """Record usage patterns for PPP learning."""
        actions: dict[str, int] = {}
        for event in context.get("recent_actions") or []:
            payload = event.get("payload") or {}
            action = payload.get("action") or payload.get("event")
            if not action:
                continue
            key = str(action)
            actions[key] = actions.get(key, 0) + 1
        if actions:
            top_actions = sorted(actions.items(), key=lambda item: item[1], reverse=True)[:5]
            record_pattern("ui_action_frequency", {"top_actions": top_actions})
        if context.get("related_errors"):
            record_pattern("error_activity", {"count": len(context.get("related_errors") or [])})

    def _log_event(self, event: str, payload: dict[str, Any]) -> None:
        """Append an internal PPP log record."""
        self.log_path.parent.mkdir(parents=True, exist_ok=True)
        record = {
            "event": event,
            "time": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "payload": payload,
        }
        with self.log_path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(record, ensure_ascii=True) + "\n")

    def _sanitize_reply(self, value: Any) -> str:
        """Return a bounded PPP reply string."""
        text = str(value or "").strip()
        if not text:
            return ""
        return text[:1200]

    def _sanitize_string_list(self, value: Any) -> list[str]:
        """Return a bounded list of short strings."""
        if not isinstance(value, list):
            return []
        out: list[str] = []
        for item in value[:12]:
            text = str(item or "").strip()
            if text:
                out.append(text[:200])
        return out

    def _sanitize_context_key_list(self, value: Any) -> list[str]:
        """Return a bounded list of simple context key names."""
        if not isinstance(value, list):
            return []
        out: list[str] = []
        for item in value[:12]:
            if not isinstance(item, str):
                continue
            text = item.strip()
            if text:
                out.append(text[:80])
        return out

    def _sanitize_suggestions(self, suggestions: Any) -> list[dict[str, Any]]:
        """Return suggestion payloads that obey PPP response policy."""
        if not isinstance(suggestions, list):
            return []
        sanitized: list[dict[str, Any]] = []
        for item in suggestions[:8]:
            if not isinstance(item, dict):
                continue
            command = str(item.get("command") or "recommend_next_step").strip().lower()
            if command not in ALLOWED_COMMANDS:
                command = "recommend_next_step"
            message = self._sanitize_reply(item.get("message"))
            if not message:
                continue
            sanitized.append(
                {
                    "id": str(item.get("id") or command)[:80],
                    "message": message,
                    "command": command,
                    "data_used": item.get("data_used") if isinstance(item.get("data_used"), dict) else {},
                    "why": self._sanitize_reply(item.get("why")),
                }
            )
        return sanitized


def _estimate_tokens(text: str) -> int:
    """Rough token estimate based on character count."""
    if not text:
        return 0
    return max(1, int(len(text) / 4))
