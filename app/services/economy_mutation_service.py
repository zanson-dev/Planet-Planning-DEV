from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

from invoices.models.accounting import AccountsStore, CostCategoryAccountMapStore
from invoices.models.workflow import IncomingWorkflowStore


class EconomyMutationService:
    def __init__(self, db: Any, *, actor_user_id: int | None) -> None:
        self.db = db
        self.actor_user_id = actor_user_id

    def set_defaults(self, *, default_main: str | None, default_misc: str | None) -> None:
        AccountsStore(self.db).set_settings(default_main_account=default_main, default_misc_account=default_misc)

    def upsert_account(self, *, account_number: str, name: str, kind: str) -> None:
        AccountsStore(self.db).upsert(account_number=account_number, name=name, kind=kind, is_active=1)

    def archive_account(self, account_number: str) -> None:
        AccountsStore(self.db).set_active(account_number, is_active=False)

    def set_project_account_mapping(self, project_id: int, *, account_number: str | None) -> None:
        store = AccountsStore(self.db)
        store.set_project_account(project_id, account_number=account_number, updated_by=self.actor_user_id)

        try:
            detected_num = int(account_number) if account_number else None
        except Exception:
            detected_num = None

        if detected_num is None:
            return

        wf_store = IncomingWorkflowStore(self.db)
        approvers = wf_store.get_project_approvers(project_id) or {}
        team_leader_user_id = approvers.get("team_leader_user_id")
        project_manager_user_id = approvers.get("project_manager_user_id")
        try:
            ceo_user_id = int((wf_store.get_settings() or {}).get("incoming_ceo_user_id") or "")
        except Exception:
            ceo_user_id = None

        now = datetime.now(UTC).replace(microsecond=0).isoformat()
        self.db.execute(
            """
            UPDATE incoming_invoice_workflow
               SET project_id=?,
                   team_leader_user_id=?,
                   project_manager_user_id=?,
                   ceo_user_id=?,
                   assigned_to_user_id=CASE
                     WHEN state='pending' AND current_step=1 THEN ?
                     WHEN state='pending' AND current_step=2 THEN ?
                     WHEN state='pending' AND current_step=3 THEN ?
                     ELSE assigned_to_user_id
                   END,
                   updated_at=?
             WHERE project_id IS NULL
               AND state='pending'
               AND detected_project_id=?
            """,
            (
                int(project_id),
                team_leader_user_id,
                project_manager_user_id,
                ceo_user_id,
                team_leader_user_id,
                project_manager_user_id,
                ceo_user_id,
                now,
                int(detected_num),
            ),
        )
        self.db.execute(
            """
            INSERT INTO incoming_invoice_review_event (incoming_id, step, action, actor_user_id, note, created_at)
            SELECT w.incoming_id, w.current_step, 'project_account_mapped', ?, ?, ?
              FROM incoming_invoice_workflow w
             WHERE w.project_id=?
               AND w.state='pending'
               AND w.detected_project_id=?
            """,
            (self.actor_user_id, f"account_number={account_number}", now, int(project_id), int(detected_num)),
        )
        self.db.commit()

    def set_cost_category_mapping(self, cost_category_id: int, *, account_number: str | None) -> None:
        CostCategoryAccountMapStore(self.db).set_mapping(
            cost_category_id,
            account_number=account_number,
            updated_by=self.actor_user_id,
        )

    def save_role_pricing(self, form: Any) -> None:
        now = datetime.now(UTC).replace(microsecond=0).isoformat()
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

        rows = self.db.execute("SELECT role_id FROM role").fetchall()
        role_ids = [int(r["role_id"]) for r in rows]

        for role_id in role_ids:
            raw = (form.get(f"hourly_rate_{role_id}") or "").strip()
            try:
                hourly_rate = float(raw) if raw else 0.0
            except Exception:
                hourly_rate = 0.0
            if hourly_rate < 0:
                hourly_rate = 0.0

            self.db.execute(
                """
                INSERT INTO economy_role_pricing (role_id, hourly_rate, updated_at, updated_by)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(role_id) DO UPDATE SET
                    hourly_rate=excluded.hourly_rate,
                    updated_at=excluded.updated_at,
                    updated_by=excluded.updated_by
                """,
                (role_id, hourly_rate, now, self.actor_user_id),
            )

        self.db.commit()

    def save_incoming_workflow_settings(
        self,
        *,
        incoming_project_id_regex: str | None,
        incoming_ceo_user_id: int | None,
    ) -> None:
        wf_store = IncomingWorkflowStore(self.db)
        wf_store.set_settings(
            incoming_project_id_regex=incoming_project_id_regex,
            incoming_ceo_user_id=incoming_ceo_user_id,
        )
        wf_store.apply_ceo_to_pending_workflows(incoming_ceo_user_id, actor_user_id=self.actor_user_id)
