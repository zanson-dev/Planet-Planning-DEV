from __future__ import annotations

import json
import sqlite3
from datetime import UTC, datetime
from typing import Any

from invoices.models.accounting import IncomingAllocationStore, ensure_accounting_schema
from invoices.models.schema import ensure_invoice_schema
from invoices.models.workflow import IncomingWorkflowStore, ensure_workflow_schema


def _utcnow_iso() -> str:
    return datetime.now(UTC).replace(microsecond=0).isoformat()


class IncomingInvoiceStore:
    def __init__(self, db: sqlite3.Connection):
        self.db = db
        ensure_invoice_schema(self.db)
        ensure_accounting_schema(self.db)
        ensure_workflow_schema(self.db)

    def list(self, *, status: str | None = None) -> list[dict[str, Any]]:
        sql = "SELECT * FROM incoming_invoice"
        params: list[Any] = []
        if status:
            sql += " WHERE status=?"
            params.append(status)
        sql += " ORDER BY incoming_id DESC"
        rows = self.db.execute(sql, params).fetchall()
        return [dict(r) for r in rows]

    def get(self, incoming_id: int) -> dict[str, Any] | None:
        row = self.db.execute("SELECT * FROM incoming_invoice WHERE incoming_id=?", (incoming_id,)).fetchone()
        if not row:
            return None
        inv = dict(row)
        versions = self.db.execute(
            "SELECT * FROM incoming_invoice_version WHERE incoming_id=? ORDER BY version DESC",
            (incoming_id,),
        ).fetchall()
        inv["versions"] = [dict(r) for r in versions]
        try:
            inv["allocations"] = IncomingAllocationStore(self.db).list_active(incoming_id)
        except Exception:
            inv["allocations"] = []
        try:
            wf_store = IncomingWorkflowStore(self.db)
            inv["workflow"] = wf_store.get_workflow(incoming_id)
            inv["review_events"] = wf_store.list_events(incoming_id)
        except Exception:
            inv["workflow"] = None
            inv["review_events"] = []
        return inv

    def create(
        self,
        *,
        status: str,
        supplier_name: str | None,
        supplier_email: str | None,
        amount: float | None,
        currency: str,
        due_date: str | None,
        received_at: str | None,
        pdf_relpath: str,
        created_by: int | None,
    ) -> int:
        now = _utcnow_iso()
        cur = self.db.cursor()
        cur.execute(
            """
            INSERT INTO incoming_invoice (
              status, supplier_name, supplier_email,
              amount, currency, due_date,
              received_at, created_by, created_at, updated_at,
              current_version, pdf_relpath
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 0, ?)
            """,
            (
                status,
                supplier_name,
                supplier_email,
                float(amount) if amount is not None else None,
                currency,
                due_date,
                received_at,
                created_by,
                now,
                now,
                pdf_relpath,
            ),
        )
        self.db.commit()
        return int(cur.lastrowid)

    def update(
        self,
        incoming_id: int,
        *,
        supplier_name: str | None,
        supplier_email: str | None,
        amount: float | None,
        currency: str,
        due_date: str | None,
        current_version: int,
        status: str,
        pdf_relpath: str,
    ):
        now = _utcnow_iso()
        self.db.execute(
            """
            UPDATE incoming_invoice
               SET supplier_name=?,
                   supplier_email=?,
                   amount=?,
                   currency=?,
                   due_date=?,
                   current_version=?,
                   status=?,
                   pdf_relpath=?,
                   updated_at=?
             WHERE incoming_id=?
            """,
            (
                supplier_name,
                supplier_email,
                float(amount) if amount is not None else None,
                currency,
                due_date,
                int(current_version),
                status,
                pdf_relpath,
                now,
                incoming_id,
            ),
        )
        self.db.commit()

    def add_version(
        self,
        incoming_id: int,
        *,
        version: int,
        snapshot: dict[str, Any],
        pdf_relpath: str,
        pdf_sha256: str,
        created_by: int | None,
    ):
        now = _utcnow_iso()
        self.db.execute(
            """
            INSERT INTO incoming_invoice_version (
              incoming_id, version, snapshot_json, pdf_relpath, pdf_sha256, created_by, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                incoming_id,
                int(version),
                json.dumps(snapshot, ensure_ascii=False, separators=(",", ":")),
                pdf_relpath,
                pdf_sha256,
                created_by,
                now,
            ),
        )
        self.db.commit()
