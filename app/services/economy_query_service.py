from __future__ import annotations

from typing import Any

from invoices.models.accounting import AccountsStore, CostCategoryAccountMapStore
from invoices.models.workflow import IncomingWorkflowStore


class EconomyQueryService:
    def __init__(self, db: Any) -> None:
        self.db = db

    def get_economy_settings_bundle(self, *, active_tab: str) -> dict[str, Any]:
        store = AccountsStore(self.db)
        accounts_all = store.list_accounts(active_only=False)
        accounts_active = [a for a in accounts_all if int(a.get("is_active") or 0) == 1]
        settings = store.get_settings()
        projects = self.db.execute("SELECT project_id, project FROM project ORDER BY project_id DESC").fetchall()
        projects = [dict(r) for r in projects]
        mappings = store.list_project_mappings()
        cost_category_mappings = CostCategoryAccountMapStore(self.db).list_mappings()

        wf_store = IncomingWorkflowStore(self.db)
        workflow_settings = wf_store.get_settings()
        users = self.db.execute("SELECT user_id, username FROM user ORDER BY username").fetchall()
        users = [dict(r) for r in users]

        role_pricing: list[dict[str, Any]] = []
        if active_tab == "pricing":
            try:
                self.db.execute(
                    """
                    CREATE TABLE IF NOT EXISTS economy_role_pricing (
                        role_id INTEGER PRIMARY KEY,
                        hourly_rate REAL NOT NULL DEFAULT 0,
                        updated_at TEXT NOT NULL,
                        updated_by INTEGER
                    )
                    """
                )
                rows = self.db.execute(
                    """
                    SELECT r.role_id,
                           r.role_name,
                           r.role_description,
                           COALESCE(p.hourly_rate, 0) AS hourly_rate
                      FROM role r
                      LEFT JOIN economy_role_pricing p ON p.role_id = r.role_id
                     ORDER BY lower(r.role_name)
                    """
                ).fetchall()
                role_pricing = [dict(r) for r in rows]
            except Exception:
                role_pricing = []

        return {
            "active_tab": active_tab,
            "accounts": accounts_all,
            "accounts_active": accounts_active,
            "acct_settings": settings,
            "projects": projects,
            "mappings": mappings,
            "workflow_settings": workflow_settings,
            "users": users,
            "cost_category_mappings": cost_category_mappings,
            "role_pricing": role_pricing,
        }
