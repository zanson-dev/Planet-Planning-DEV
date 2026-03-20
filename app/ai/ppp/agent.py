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
from .contracts import build_context_contract, build_response_contract, build_status_contract
from .context7_presets import load_context7_presets
from .mcp_settings import load_mcp_settings
from .memory import record_pattern, record_preference
from .permissions import ALLOWED_COMMANDS, CommandDecision, describe_command_policy, evaluate_command
from .sandbox import resolve_ppp_path
from .tools.summarizer import summarize_project
from .tools.suggestion_engine import find_suggestions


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
            "user": {
                "authenticated": bool(self.user),
                "roles": [str(role) for role in self.roles[:8]],
                "role_count": len(self.roles),
            },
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
        meta = {
            "context_tokens_est": _estimate_tokens(json.dumps(context, ensure_ascii=True)),
            "requires_confirmation": decision.requires_confirmation,
            "command": decision.command,
            "command_read_only": decision.read_only,
            "llm_used": not bypass_llm,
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
