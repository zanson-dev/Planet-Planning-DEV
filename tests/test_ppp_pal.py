from __future__ import annotations

import json

from ai.ppp.agent import LocalLLMClient, PPPAgent
from ai.ppp.context7_presets import load_context7_presets
from ai.ppp.context_builder import build_context
from ai.ppp.contracts import PPP_CONTEXT_SCHEMA_VERSION, PPP_RESPONSE_SCHEMA_VERSION, PPP_STATUS_SCHEMA_VERSION
from ai.ppp.mcp_settings import load_mcp_settings
from ai.ppp.permissions import evaluate_command
from ai.ppp.sandbox import PPPSandboxError, ensure_within_ppp, resolve_ppp_path


def test_ppp_sandbox_blocks_paths_outside_ppp_root():
    try:
        ensure_within_ppp("../secrets.txt")
    except PPPSandboxError as exc:
        assert "outside sandbox" in str(exc)
    else:
        raise AssertionError("Expected PPP sandbox to block outside path")


def test_ppp_context7_loader_rejects_paths_outside_ppp_root(monkeypatch):
    load_context7_presets.cache_clear()
    monkeypatch.setenv("CONTEXT7_PRESETS_JSON", "../config/context7_presets.json")
    result = load_context7_presets()
    assert result["enabled"] is False
    assert "outside sandbox" in result["error"]
    load_context7_presets.cache_clear()


def test_ppp_mcp_loader_rejects_paths_outside_ppp_root(monkeypatch):
    load_mcp_settings.cache_clear()
    monkeypatch.setenv("PPP_MCP_JSON", "../../.vscode/mcp.json")
    result = load_mcp_settings()
    assert result["enabled"] is False
    assert "outside sandbox" in result["error"]
    load_mcp_settings.cache_clear()


def test_ppp_mcp_loader_reads_local_config_from_ppp_sandbox(monkeypatch):
    config_dir = resolve_ppp_path("config")
    config_dir.mkdir(parents=True, exist_ok=True)
    config_path = resolve_ppp_path("config", "mcp.test.json")
    config_path.write_text(
        json.dumps(
            {
                "servers": {
                    "local_ok": {"url": "http://127.0.0.1:9000"},
                    "remote_blocked": {"url": "https://example.com/mcp"},
                }
            },
            ensure_ascii=True,
        ),
        encoding="utf-8",
    )
    load_mcp_settings.cache_clear()
    monkeypatch.setenv("PPP_MCP_JSON", "config/mcp.test.json")
    result = load_mcp_settings()
    assert result["enabled"] is True
    assert result["source"] == "config/mcp.test.json"
    server_map = {entry["name"]: entry for entry in result["servers"]}
    assert server_map["local_ok"]["available"] is True
    assert server_map["remote_blocked"]["available"] is False
    assert server_map["remote_blocked"]["blocked_reason"] == "remote_endpoint"
    config_path.unlink(missing_ok=True)
    load_mcp_settings.cache_clear()


def test_ppp_llm_client_prefers_ppp_specific_env(monkeypatch):
    monkeypatch.setenv("PPP_LLM_ENDPOINT", "http://127.0.0.1:11434/api/chat")
    monkeypatch.setenv("PPP_LLM_MODEL", "demo-local")
    monkeypatch.setenv("PPP_LLM_FORMAT", "ollama")
    monkeypatch.setenv("PPP_LLM_TIMEOUT_SEC", "9")
    client = LocalLLMClient()
    assert client.endpoint == "http://127.0.0.1:11434/api/chat"
    assert client.model == "demo-local"
    assert client.format == "ollama"
    assert client.timeout == 9


def test_ppp_llm_client_rejects_remote_endpoint(monkeypatch):
    monkeypatch.setenv("PPP_LLM_ENDPOINT", "https://api.example.com/v1/chat")
    client = LocalLLMClient()
    try:
        client._ensure_local()
    except Exception as exc:
        assert "local-only" in str(exc)
    else:
        raise AssertionError("Expected PPP local-only endpoint enforcement")


def test_ppp_read_only_command_does_not_require_confirmation():
    decision = evaluate_command("summarize_project", confirmed=False)
    assert decision.allowed is True
    assert decision.read_only is True
    assert decision.requires_confirmation is False


def test_ppp_mutating_command_requires_confirmation_and_backend_authorization():
    decision = evaluate_command("archive_project", confirmed=False)
    assert decision.allowed is True
    assert decision.read_only is False
    assert decision.requires_confirmation is True
    assert "backend authorization" in decision.reason


def test_ppp_agent_returns_pal_message_for_unconfirmed_mutating_command():
    agent = PPPAgent(db=None, user={"user_id": 1, "username": "demo"}, roles=["ADMIN"], permissions=[])
    response = agent.handle_message(
        message="Archive this project",
        page="project_details",
        ui_context={"project_id": 1},
        command="archive_project",
        confirmed=False,
        selected_task_ids=[],
    )
    assert "backend authorization" in response.message
    assert response.requires_confirmation is True
    assert response.meta["command"] == "archive_project"
    assert response.meta["command_read_only"] is False


def test_ppp_agent_returns_pal_message_for_disallowed_command():
    agent = PPPAgent(db=None, user={"user_id": 1, "username": "demo"}, roles=["ADMIN"], permissions=[])
    response = agent.handle_message(
        message="Delete everything",
        page="dashboard",
        ui_context={},
        command="drop_database",
        confirmed=False,
        selected_task_ids=[],
    )
    assert response.message == "I'm not allowed to do that yet."
    assert response.requires_confirmation is False


def test_ppp_context_builder_exposes_explicit_backend_mediated_contract():
    context = build_context(
        db=None,
        user={"user_id": 1, "username": "demo"},
        roles=["ADMIN"],
        permissions=["projects.read"],
        page="project_details",
        ui_context={
            "project_id": 99,
            "validation_errors": [{"field": "name", "message": "Required"}],
            "contexts": {"raw_form": {"secret": "should-not-leak"}},
            "raw_payload": {"token": "blocked"},
        },
        selected_task_ids=[1, 2],
    )
    contract = context["context_contract"]
    assert contract["schema_version"] == PPP_CONTEXT_SCHEMA_VERSION
    assert contract["backend_mediated"] is True
    assert contract["local_only"] is True
    assert contract["read_only_default"] is True
    assert "allowed_commands" in contract
    assert "raw_payload" not in context
    assert "contexts" not in context["ui_context"]
    assert context["ui_context"]["context_keys"] == ["raw_form"]


def test_ppp_agent_exposes_response_contract_and_sanitizes_llm_payload(monkeypatch):
    agent = PPPAgent(db=None, user={"user_id": 1, "username": "demo"}, roles=["ADMIN"], permissions=[])
    monkeypatch.setattr(
        agent,
        "_call_llm",
        lambda messages: json.dumps(
            {
                "reply": "A" * 1400,
                "data_used": ["current_page", {"bad": "value"}, "active_project"],
                "why": ["context ok", 123, "B" * 300],
            }
        ),
    )
    response = agent.handle_message(
        message="Explain this",
        page="dashboard",
        ui_context={},
        command=None,
        confirmed=False,
        selected_task_ids=[],
    )
    assert response.response_contract["schema_version"] == PPP_RESPONSE_SCHEMA_VERSION
    assert response.response_contract["backend_controlled"] is True
    assert len(response.message) == 1200
    assert response.data_used == ["current_page", "active_project"]
    assert response.why[0] == "context ok"
    assert response.why[1] == "123"
    assert len(response.why[2]) == 200


def test_ppp_agent_sanitizes_suggestions_to_allowed_commands():
    agent = PPPAgent(db=None, user={"user_id": 1, "username": "demo"}, roles=["ADMIN"], permissions=[])
    cleaned = agent._sanitize_suggestions(
        [
            {"id": "bad", "message": "Test", "command": "drop_database", "data_used": ["bad"], "why": "unsafe"},
            {"id": "ok", "message": "Good", "command": "recommend_next_step", "data_used": {"x": 1}, "why": "safe"},
        ]
    )
    assert cleaned[0]["command"] == "recommend_next_step"
    assert cleaned[0]["data_used"] == {}
    assert cleaned[1]["command"] == "recommend_next_step"
    assert cleaned[1]["data_used"] == {"x": 1}


def test_ppp_agent_exposes_status_contract_and_policy_summary():
    agent = PPPAgent(db=None, user={"user_id": 1, "username": "demo"}, roles=["ADMIN"], permissions=[])
    status = agent.describe_status()
    assert status["status_contract"]["schema_version"] == PPP_STATUS_SCHEMA_VERSION
    assert status["status_contract"]["backend_controlled"] is True
    assert status["policy"]["read_only_default"] is True
    assert status["policy"]["confirmation_required_for_mutating"] is True
    assert status["policy"]["allowed_command_count"] >= status["policy"]["mutating_command_count"]
    assert status["user"]["authenticated"] is True


def test_ppp_agent_uses_degraded_pal_message_when_llm_is_unavailable(monkeypatch):
    agent = PPPAgent(db=None, user={"user_id": 1, "username": "demo"}, roles=["ADMIN"], permissions=[])
    monkeypatch.setattr(agent.llm, "chat", lambda messages: (_ for _ in ()).throw(RuntimeError("offline")))
    response = agent.handle_message(
        message="Summarize the page",
        page="dashboard",
        ui_context={},
        command=None,
        confirmed=False,
        selected_task_ids=[],
    )
    assert "säkert driftläge" in response.message
    assert "I cannot reach the local LLM" not in response.message
    assert response.meta["llm_used"] is False
    assert response.meta["degraded_mode"] == "llm_unavailable"
    assert response.meta["no_bubble"] is True
