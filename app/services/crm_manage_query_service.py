from __future__ import annotations

import csv
import io
from datetime import date, datetime, timedelta
from typing import Any, Callable

from dao.client_management_dao import ClientManagementDAO


class CrmManageQueryService:
    def __init__(self, *, dao_factory: Callable[[], ClientManagementDAO]) -> None:
        self.dao_factory = dao_factory

    def _to_int(self, value: Any) -> int | None:
        raw = (value or "").strip() if isinstance(value, str) else value
        if raw in (None, ""):
            return None
        try:
            return int(raw)
        except Exception:
            return None

    def _today_iso(self) -> str:
        return date.today().isoformat()

    def _compute_contract_stats(self, contracts: list[dict[str, Any]]) -> dict[str, Any]:
        today = date.today()
        horizon = today + timedelta(days=90)
        total_value = 0.0
        active = 0
        expiring_90 = 0

        for row in contracts:
            status = (row.get("status") or "").lower()
            value = row.get("contract_value")
            if value is not None:
                try:
                    total_value += float(value)
                except Exception:
                    pass
            if status in {"active", "signed", "running"}:
                active += 1

            end_raw = row.get("end_date")
            if end_raw:
                try:
                    end_date = datetime.strptime(end_raw[:10], "%Y-%m-%d").date()
                    if today <= end_date <= horizon:
                        expiring_90 += 1
                except Exception:
                    pass

        return {
            "total_contract_value": round(total_value, 2),
            "active_contracts": active,
            "expiring_90": expiring_90,
            "contract_count": len(contracts),
        }

    def _compute_pipeline_stats(self, opportunities: list[dict[str, Any]]) -> dict[str, Any]:
        weighted = 0.0
        total = 0.0
        by_stage: dict[str, int] = {}

        for row in opportunities:
            stage = (row.get("stage") or "lead").lower()
            by_stage[stage] = by_stage.get(stage, 0) + 1
            val = row.get("estimated_value")
            prob = row.get("probability") or 0
            try:
                v = float(val or 0)
            except Exception:
                v = 0.0
            try:
                p = max(0.0, min(100.0, float(prob)))
            except Exception:
                p = 0.0
            total += v
            weighted += v * (p / 100.0)

        return {
            "pipeline_total": round(total, 2),
            "pipeline_weighted": round(weighted, 2),
            "opportunity_count": len(opportunities),
            "by_stage": by_stage,
        }

    def base_context(self) -> dict[str, Any]:
        dao = self.dao_factory()
        return {
            "clients": [dict(r) for r in dao.list_clients()],
            "companies": [dict(r) for r in dao.list_companies()],
        }

    def get_contracts_view_bundle(self) -> dict[str, Any]:
        ctx = self.base_context()
        contracts = [dict(r) for r in self.dao_factory().list_contracts()]
        stats = self._compute_contract_stats(contracts)

        upcoming_renewals = []
        today = date.today()
        for row in contracts:
            if not row.get("end_date"):
                continue
            try:
                end_dt = datetime.strptime(row["end_date"][:10], "%Y-%m-%d").date()
            except Exception:
                continue
            notice_days = row.get("renewal_notice_days") or 60
            try:
                notice_days = int(notice_days)
            except Exception:
                notice_days = 60
            notice_date = end_dt - timedelta(days=notice_days)
            if today <= notice_date <= today + timedelta(days=90):
                row2 = dict(row)
                row2["notice_date"] = notice_date.isoformat()
                upcoming_renewals.append(row2)

        return {
            **ctx,
            "contracts": contracts,
            "upcoming_renewals": upcoming_renewals,
            "stats": stats,
            "today": self._today_iso(),
        }

    def get_contacts_view_bundle(self) -> dict[str, Any]:
        ctx = self.base_context()
        contacts = [dict(r) for r in self.dao_factory().list_contacts()]
        primary_count = sum(1 for c in contacts if int(c.get("is_primary") or 0) == 1)
        decision_makers = sum(
            1 for c in contacts if (c.get("decision_level") or "").lower() in {"owner", "ceo", "decision-maker"}
        )
        return {
            **ctx,
            "contacts": contacts,
            "primary_count": primary_count,
            "decision_makers": decision_makers,
        }

    def get_client_economy_bundle(self) -> dict[str, Any]:
        dao = self.dao_factory()
        contracts = [dict(r) for r in dao.list_contracts()]
        opportunities = [dict(r) for r in dao.list_opportunities()]
        contract_stats = self._compute_contract_stats(contracts)
        pipeline_stats = self._compute_pipeline_stats(opportunities)

        by_client: dict[str, dict[str, float | int]] = {}
        for c in contracts:
            name = c.get("client_name") or "-"
            row = by_client.setdefault(name, {"contract_value": 0.0, "contracts": 0, "pipeline": 0.0})
            row["contracts"] += 1
            try:
                row["contract_value"] += float(c.get("contract_value") or 0)
            except Exception:
                pass
        for o in opportunities:
            name = o.get("client_name") or "-"
            row = by_client.setdefault(name, {"contract_value": 0.0, "contracts": 0, "pipeline": 0.0})
            try:
                row["pipeline"] += float(o.get("estimated_value") or 0)
            except Exception:
                pass

        client_rows = [
            {
                "client_name": name,
                "contract_value": round(values["contract_value"], 2),
                "contracts": values["contracts"],
                "pipeline": round(values["pipeline"], 2),
                "total": round(values["contract_value"] + values["pipeline"], 2),
            }
            for name, values in by_client.items()
        ]
        client_rows.sort(key=lambda x: x["total"], reverse=True)

        return {
            "contract_stats": contract_stats,
            "pipeline_stats": pipeline_stats,
            "client_rows": client_rows,
            "contracts": contracts,
            "opportunities": opportunities,
            "today": self._today_iso(),
        }

    def get_client_reports_bundle(self, *, client_id: int | None, stage: str | None) -> dict[str, Any]:
        ctx = self.base_context()
        dao = self.dao_factory()
        opportunities = [dict(r) for r in dao.list_opportunities(client_id=client_id, stage=stage)]
        contracts = [dict(r) for r in dao.list_contracts()]
        if client_id:
            contracts = [c for c in contracts if self._to_int(c.get("client_id")) == client_id]
        pipeline_stats = self._compute_pipeline_stats(opportunities)
        return {
            **ctx,
            "opportunities": opportunities,
            "contracts": contracts,
            "pipeline_stats": pipeline_stats,
            "selected_client_id": client_id,
            "selected_stage": stage or "",
        }

    def get_client_reports_export_csv(self, *, client_id: int | None, stage: str | None) -> str:
        opportunities = [dict(r) for r in self.dao_factory().list_opportunities(client_id=client_id, stage=stage)]
        out = io.StringIO()
        writer = csv.writer(out)
        writer.writerow([
            "project_name",
            "client_name",
            "company_name",
            "stage",
            "probability",
            "estimated_value",
            "expected_start_date",
            "decision_date",
            "priority",
        ])
        for row in opportunities:
            writer.writerow([
                row.get("project_name") or "",
                row.get("client_name") or "",
                row.get("company_name") or "",
                row.get("stage") or "",
                row.get("probability") or "",
                row.get("estimated_value") or "",
                row.get("expected_start_date") or "",
                row.get("decision_date") or "",
                row.get("priority") or "",
            ])
        return out.getvalue()

    def get_client_settings_bundle(self) -> dict[str, Any]:
        settings = self.dao_factory().get_settings()
        defaults = {
            "default_renewal_notice_days": "60",
            "default_quote_valid_days": "30",
            "high_value_threshold": "1000000",
            "pipeline_followup_days": "14",
            "require_company_on_contract": "1",
            "enable_risk_review": "1",
            "default_contract_status": "draft",
        }
        for key, value in defaults.items():
            settings.setdefault(key, value)
        return {"settings": settings}
