from __future__ import annotations

import json
from typing import Any

from invoices.models.accounting import AccountsStore, CostCategoryAccountMapStore
from invoices.models.incoming_invoice import IncomingInvoiceStore
from invoices.models.workflow import IncomingWorkflowStore
from invoices.services.storage import get_invoice_mode


class IncomingInvoiceQueryService:
    def __init__(self, db: Any) -> None:
        self.db = db

    def get_list_bundle(self, *, roles: set[str], user_id: int | None, poll_stats: dict[str, Any] | None = None) -> dict[str, Any]:
        IncomingWorkflowStore(self.db)  # schema guard

        sql = """
            SELECT i.*,
                   w.project_id AS wf_project_id,
                   w.detected_project_id AS wf_detected_project_id,
                   w.current_step AS wf_current_step,
                   w.state AS wf_state,
                   w.assigned_to_user_id AS wf_assigned_to_user_id,
                   au.username AS wf_assigned_username
              FROM incoming_invoice i
              LEFT JOIN incoming_invoice_workflow w ON w.incoming_id = i.incoming_id
              LEFT JOIN user au ON au.user_id = w.assigned_to_user_id
        """
        params: list[object] = []
        if "ADMIN" not in roles:
            sql += """
             WHERE i.created_by=?
                OR w.assigned_to_user_id=?
                OR w.team_leader_user_id=?
                OR w.project_manager_user_id=?
                OR w.ceo_user_id=?
            """
            params.extend([user_id, user_id, user_id, user_id, user_id])
        sql += " ORDER BY i.incoming_id DESC"

        rows = self.db.execute(sql, params).fetchall()
        invoices = [dict(r) for r in rows]
        return {
            "invoices": invoices,
            "invoice_mode": get_invoice_mode(),
            "poll_stats": poll_stats,
            "is_admin": ("ADMIN" in roles),
            "user_id": user_id,
        }

    def prepare_invoice_for_view(self, incoming_id: int, *, roles: set[str], user_id: int | None) -> dict[str, Any] | None:
        store = IncomingInvoiceStore(self.db)
        invoice = store.get(incoming_id)
        if not invoice:
            return None

        workflow_store = IncomingWorkflowStore(self.db)
        if not invoice.get("workflow") and ("ADMIN" in roles or self._is_creator(invoice, user_id)):
            source_texts, source_subject, source_filename = self._extract_workflow_sources(invoice)
            workflow_store.ensure_workflow_for_incoming(
                incoming_id,
                source_texts=source_texts,
                source_email_subject=source_subject,
                source_filename=source_filename,
                actor_user_id=user_id,
            )
            invoice = store.get(incoming_id) or invoice

        try:
            workflow = invoice.get("workflow") if isinstance(invoice.get("workflow"), dict) else None
            if workflow and workflow.get("project_id") is None and workflow.get("detected_project_id") is not None:
                detected_num = workflow.get("detected_project_id")
                workflow_store.refresh_workflow_from_sources(
                    incoming_id,
                    source_texts=[f"Project: {detected_num}"],
                    actor_user_id=user_id,
                    note="auto_attach_from_detected",
                )
                invoice = store.get(incoming_id) or invoice
        except Exception:
            pass

        return invoice

    def get_detail_bundle(
        self,
        incoming_id: int,
        *,
        invoice: dict[str, Any],
        roles: set[str],
        user_id: int | None,
    ) -> dict[str, Any]:
        workflow_store = IncomingWorkflowStore(self.db)
        accounts_store = AccountsStore(self.db)
        accounts = accounts_store.list_accounts(active_only=True)
        settings = accounts_store.get_settings()
        projects = self.db.execute("SELECT project_id, project FROM project ORDER BY project_id DESC").fetchall()
        cost_categories = self.db.execute("SELECT category_id, name FROM cost_category ORDER BY name").fetchall()

        cost_cat_map = {
            int(r["cost_category_id"]): (r["account_number"] or "")
            for r in CostCategoryAccountMapStore(self.db).list_mappings()
            if r.get("cost_category_id") is not None
        }

        project_default_account = None
        try:
            workflow = (invoice.get("workflow") or {}) if isinstance(invoice.get("workflow"), dict) else None
            workflow_project_id = workflow.get("project_id") if workflow else None
            if workflow_project_id is not None:
                project_default_account = accounts_store.get_project_account(int(workflow_project_id))
        except Exception:
            project_default_account = None

        users: list[dict[str, Any]] = []
        if "ADMIN" in roles:
            users = [dict(r) for r in self.db.execute("SELECT user_id, username FROM user ORDER BY username").fetchall()]

        return {
            "invoice": invoice,
            "invoice_mode": get_invoice_mode(),
            "accounts": accounts,
            "projects": [dict(r) for r in projects],
            "acct_settings": settings,
            "cost_categories": [dict(r) for r in cost_categories],
            "cost_cat_account_map": cost_cat_map,
            "project_default_account": project_default_account,
            "can_act": workflow_store.can_act_on_incoming(incoming_id, user_id=user_id, roles=roles),
            "is_admin": ("ADMIN" in roles),
            "users": users,
        }

    def get_workflow_sources(self, incoming_id: int) -> tuple[list[str], str | None, str | None]:
        invoice = IncomingInvoiceStore(self.db).get(incoming_id)
        if not invoice:
            raise LookupError("Incoming invoice not found")
        return self._extract_workflow_sources(invoice)

    @staticmethod
    def _is_creator(invoice: dict[str, Any], user_id: int | None) -> bool:
        try:
            return invoice.get("created_by") is not None and int(invoice["created_by"]) == int(user_id or -1)
        except Exception:
            return False

    @staticmethod
    def _extract_workflow_sources(invoice: dict[str, Any]) -> tuple[list[str], str | None, str | None]:
        source_texts: list[str] = []
        source_subject = None
        source_filename = None
        try:
            versions = invoice.get("versions") or []
            if versions:
                snapshot = json.loads((versions[0] or {}).get("snapshot_json") or "{}")
                pdf_meta = snapshot.get("pdf_meta") or {}
                if isinstance(pdf_meta, dict):
                    source_texts.append(str(pdf_meta.get("text_preview") or ""))
                source_subject = snapshot.get("email_subject") or None
                source_filename = snapshot.get("original_filename") or snapshot.get("attachment_filename") or None
        except Exception:
            pass
        return source_texts, source_subject, source_filename
