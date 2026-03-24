from __future__ import annotations

import importlib.util
from pathlib import Path
from typing import Any

from services.project_query_service import ProjectQueryService


class IntegrationRegistryQueryService:
    def __init__(self, db: Any, repo_root: str | None = None) -> None:
        self.db = db
        self.projects = ProjectQueryService(db)
        self.repo_root = Path(repo_root or Path(__file__).resolve().parents[2])

    def _demo_project(self) -> dict[str, Any] | None:
        row = self.db.execute(
            "SELECT project_id, project FROM project WHERE project LIKE 'DEMO -%' ORDER BY project_id ASC LIMIT 1"
        ).fetchone()
        if not row:
            return None
        return {"project_id": int(row["project_id"]), "project_name": row["project"]}

    def _load_companion_mock_gateway(self):
        module_path = (
            self.repo_root
            / "pp_mobile_companion"
            / "backend"
            / "app"
            / "integrations"
            / "main_app"
            / "mock_gateway.py"
        )
        if not module_path.is_file():
            return None
        spec = importlib.util.spec_from_file_location("pp_mobile_companion_mock_gateway", module_path)
        if not spec or not spec.loader:
            return None
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    def get_registry_bundle(self) -> dict[str, Any]:
        project = self._demo_project()
        if not project:
            return {
                "summary": {"integrations": 0, "sources": 0, "healthy": 0, "companion": "Missing"},
                "registry": [],
                "sources": [],
                "adapters": [],
                "event_log": [],
                "diagnostics": [],
            }

        project_id = project["project_id"]
        reporting = self.projects.get_project_reporting_bundle(project_id) or {"kpis": [], "readiness": []}
        economy = self.projects.get_project_economy_overview_bundle() or {"projects": []}
        economy_row = next(
            (item for item in economy.get("projects") or [] if int(item.get("project_id") or 0) == project_id),
            {},
        )
        kpis = {item.get("label"): item.get("value") for item in reporting.get("kpis") or []}
        readiness = {item.get("stream"): item.get("status") for item in reporting.get("readiness") or []}
        companion_exists = (self.repo_root / "pp_mobile_companion").is_dir()
        companion_gateway = self._load_companion_mock_gateway() if companion_exists else None
        companion_contracts = [
            {
                "contract": "auth_adapter",
                "status": "Ready" if companion_exists else "Missing",
                "detail": "Companion backend carries an explicit auth adapter against the main app model.",
            },
            {
                "contract": "mobile_work_order_contract",
                "status": "Ready" if companion_exists else "Missing",
                "detail": "Shared contract for assigned work orders and field execution context.",
            },
            {
                "contract": "mobile_time_entry_contract",
                "status": "Ready" if companion_exists else "Missing",
                "detail": "Shared contract for time tracking that can flow back to web reporting and economy.",
            },
        ]
        work_orders = []
        time_entry = None
        if companion_gateway is not None:
            try:
                work_orders = companion_gateway.list_mobile_work_orders_for_user(external_user_id="1")
            except Exception:
                work_orders = []
            try:
                time_entry = companion_gateway.create_mobile_time_entry_for_user(
                    external_user_id="1",
                    payload={
                        "work_order_id": 101,
                        "entry_type": "work",
                        "started_at": "2026-03-23T07:00:00",
                        "ended_at": "2026-03-23T10:30:00",
                        "status": "submitted",
                        "comment": "Field handoff to web reporting",
                    },
                )
            except Exception:
                time_entry = None

        field_handoff = []
        if work_orders:
            first = work_orders[0]
            field_handoff.append(
                {
                    "step": "Work order assigned",
                    "status": str(first.get("title") or "-"),
                    "detail": f"{first.get('project_name') or '-'} / {first.get('external_project_id') or '-'}",
                }
            )
        if time_entry:
            field_handoff.append(
                {
                    "step": "Time entry created",
                    "status": str(time_entry.get("status") or "-"),
                    "detail": f"{time_entry.get('work_order_title') or '-'} / {time_entry.get('external_project_id') or '-'}",
                }
            )
        if work_orders or time_entry:
            field_handoff.append(
                {
                    "step": "Web impact",
                    "status": readiness.get("Production controls") or "Ready for reporting",
                    "detail": "Field signals are prepared to flow into web reporting, production and analytics.",
                }
            )

        registry = [
            {
                "platform": "SAP-motsvarighet",
                "role": "Financial source of truth",
                "status": "Active",
                "signal": f"ÄTA-värde {economy_row.get('change_order_value') or 0}",
                "destination": f"/project/{project_id}/economy",
            },
            {
                "platform": "Procore-motsvarighet",
                "role": "Project execution source of truth",
                "status": "Active",
                "signal": readiness.get("Production controls") or "-",
                "destination": f"/project/{project_id}/production",
            },
            {
                "platform": "ACC-motsvarighet",
                "role": "Documents / drawings / BIM",
                "status": "Active",
                "signal": readiness.get("Document release") or "-",
                "destination": f"/project/{project_id}/documents",
            },
            {
                "platform": "Primavera-motsvarighet",
                "role": "Schedule source of truth",
                "status": "Active",
                "signal": kpis.get("Schedule progress") or "-",
                "destination": f"/project/{project_id}/schedule",
            },
            {
                "platform": "Power BI-motsvarighet",
                "role": "Analytics / management layer",
                "status": "Active",
                "signal": readiness.get("Risk pressure") or "-",
                "destination": "/dashboards",
            },
            {
                "platform": "PP Mobile Companion",
                "role": "Field / mobile mode",
                "status": "Ready" if companion_exists else "Missing",
                "signal": f"{len(companion_contracts)} shared contracts ready" if companion_exists else "No companion support found",
                "destination": "/settings/integrations",
            },
        ]

        sources = [
            {"domain": "Finance", "owner": "SAP-motsvarighet", "truth": "Budget, cost estimate, incoming/outgoing and ÄTA value"},
            {"domain": "Execution", "owner": "Procore-motsvarighet", "truth": "Production, diary, checklistor and daily site controls"},
            {"domain": "Documents", "owner": "ACC-motsvarighet", "truth": "Ritningar, modeller, revisionslogg and release gates"},
            {"domain": "Planning", "owner": "Primavera-motsvarighet", "truth": "Main schedule, WBS and execution windows"},
            {"domain": "Analytics", "owner": "Power BI-motsvarighet", "truth": "Reporting, dashboard signals and management KPIs"},
        ]

        diagnostics = [
            {
                "name": "Source-of-truth mapping",
                "status": "Healthy",
                "detail": "ERP, execution, documents, planning and analytics are now mapped in the demo story.",
            },
            {
                "name": "Project command center bridge",
                "status": "Healthy",
                "detail": "Reporting and dashboard views share signals for risk, docs, production and ÄTA.",
            },
            {
                "name": "Mobile companion support",
                "status": "Healthy" if companion_exists else "Watching",
                "detail": "Companion repo detected with shared auth/work order/time contracts." if companion_exists else "Companion repo not detected in current workspace.",
            },
        ]
        adapters = [
            {
                "adapter": "finance.project_structure",
                "mode": "internal-mapped",
                "status": "Healthy",
                "flow": "Budget, cost estimate, invoices and change orders",
            },
            {
                "adapter": "execution.workspace",
                "mode": "internal-mapped",
                "status": "Healthy",
                "flow": "Production, diary, quality and checklist controls",
            },
            {
                "adapter": "documents.release",
                "mode": "internal-mapped",
                "status": "Healthy",
                "flow": "Drawings, models, workdocs and release gates",
            },
            {
                "adapter": "planning.master_schedule",
                "mode": "internal-mapped",
                "status": "Healthy",
                "flow": "WBS, gantt and execution windows",
            },
            {
                "adapter": "field.mobile_companion",
                "mode": "planned-bridge",
                "status": "Healthy" if companion_exists else "Watching",
                "flow": "Shared contracts for work orders and time tracking",
            },
        ]
        event_log = [
            {
                "when": "2026-03-23",
                "stream": "finance.project_structure",
                "event": f"ÄTA-värde synkat till ekonomiöversikt ({economy_row.get('change_order_value') or 0})",
                "impact": "ERP narrative and project economy are aligned",
            },
            {
                "when": "2026-03-23",
                "stream": "documents.release",
                "event": f"Dokumentrelease uppdaterad ({readiness.get('Document release') or '-'})",
                "impact": "Planning and document control share execution readiness",
            },
            {
                "when": "2026-03-23",
                "stream": "execution.workspace",
                "event": f"Produktionskontroller uppdaterade ({readiness.get('Production controls') or '-'})",
                "impact": "Production and quality share the same operational signal",
            },
            {
                "when": "2026-03-23",
                "stream": "analytics.management_layer",
                "event": f"Ledningssignal uppdaterad ({readiness.get('Risk pressure') or '-'})",
                "impact": "Dashboard and reporting share the same management picture",
            },
            {
                "when": "2026-03-23",
                "stream": "field.mobile_companion",
                "event": f"{len(companion_contracts)} shared contracts ready for mobile handoff" if companion_exists else "Mobile handoff still waiting for companion runtime bridge",
                "impact": "Field mode is now visible in the same integration registry as the main app",
            },
        ]

        return {
            "summary": {
                "integrations": len(registry),
                "sources": len(sources),
                "healthy": sum(1 for item in diagnostics if item["status"] == "Healthy"),
                "companion": "Ready" if companion_exists else "Missing",
            },
            "registry": registry,
            "sources": sources,
            "companion_contracts": companion_contracts,
            "field_handoff": field_handoff,
            "adapters": adapters,
            "event_log": event_log,
            "diagnostics": diagnostics,
        }
