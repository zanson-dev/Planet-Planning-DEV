from __future__ import annotations

from datetime import datetime
from typing import Any, Callable

from dao.clientlist_dao import ClientListDAO
from dao.companies_dao import CompaniesDAO


class CrmQueryService:
    def __init__(
        self,
        db: Any,
        *,
        client_dao_factory: Callable[[], ClientListDAO],
        company_dao_factory: Callable[[], CompaniesDAO],
    ) -> None:
        self.db = db
        self.client_dao_factory = client_dao_factory
        self.company_dao_factory = company_dao_factory

    def list_areas(self) -> list[dict[str, Any]]:
        rows = self.db.execute(
            """
            SELECT area_id, area_name
              FROM area
             ORDER BY area_name COLLATE NOCASE
            """
        ).fetchall()
        return [dict(r) for r in rows]

    def format_created(self, value: Any) -> str:
        raw = (value or "").strip() if isinstance(value, str) else ""
        if not raw:
            return "-"
        try:
            return datetime.fromisoformat(raw.replace("Z", "")).strftime("%Y-%m-%d %H:%M")
        except Exception:
            normalized = raw.replace("T", " ")
            return normalized[:16] if len(normalized) >= 16 else normalized

    def get_clients_page_bundle(self) -> dict[str, Any]:
        areas = self.list_areas()
        area_map = {a.get("area_id"): a.get("area_name") for a in areas}

        companies = []
        for row in self.company_dao_factory().all():
            comp = dict(row)
            comp["area_name"] = area_map.get(comp.get("area_id")) or "-"
            companies.append(comp)

        company_map = {c.get("company_id"): c for c in companies}
        clients = []
        for row in self.client_dao_factory().all():
            item = dict(row)
            company = company_map.get(item.get("company_id")) or {}
            item["area_name"] = area_map.get(company.get("area_id")) or "-"
            item["company_name_display"] = company.get("company_name") or item.get("company_name") or "-"
            item["created_display"] = self.format_created(item.get("create_date"))
            clients.append(item)

        return {"areas": areas, "companies": companies, "clients": clients}

    def get_companies_page_bundle(self) -> dict[str, Any]:
        areas = self.list_areas()
        area_map = {a.get("area_id"): a.get("area_name") for a in areas}
        companies = []
        for row in self.company_dao_factory().all():
            item = dict(row)
            item["area_name"] = area_map.get(item.get("area_id")) or "-"
            companies.append(item)
        return {"areas": areas, "companies": companies}

    def list_clients_api(self) -> list[dict[str, Any]]:
        return [dict(r) for r in self.client_dao_factory().all()]

    def get_client_api(self, client_id: int) -> dict[str, Any] | None:
        row = self.client_dao_factory().get(client_id)
        return dict(row) if row else None
