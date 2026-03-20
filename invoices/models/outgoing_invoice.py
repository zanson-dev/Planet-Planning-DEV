from __future__ import annotations

import json
import sqlite3
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any, Iterable

from invoices.models.schema import ensure_invoice_schema

def _utcnow_iso() -> str:
    return datetime.now(UTC).replace(microsecond=0).isoformat()


@dataclass(frozen=True)
class OutgoingInvoiceRow:
    invoice_id: int
    project_id: int
    status: str
    invoice_number: str | None
    customer_name: str
    customer_email: str | None
    customer_address: str | None
    currency: str
    vat_rate: float
    discount_rate: float
    notes: str | None
    issue_date: str | None
    due_date: str | None
    locked_at: str | None
    created_by: int | None
    created_at: str
    updated_at: str
    current_version: int
    total_net: float
    total_vat: float
    total_gross: float
    pdf_relpath: str | None
    sent_at: str | None
    paid_at: str | None
    cancelled_at: str | None


class OutgoingInvoiceStore:
    def __init__(self, db: sqlite3.Connection):
        self.db = db
        ensure_invoice_schema(self.db)

    def list(self, *, status: str | None = None) -> list[dict[str, Any]]:
        sql = "SELECT * FROM outgoing_invoice"
        params: list[Any] = []
        if status:
            sql += " WHERE status=?"
            params.append(status)
        sql += " ORDER BY invoice_id DESC"
        rows = self.db.execute(sql, params).fetchall()
        return [dict(r) for r in rows]

    def get(self, invoice_id: int) -> dict[str, Any] | None:
        row = self.db.execute("SELECT * FROM outgoing_invoice WHERE invoice_id=?", (invoice_id,)).fetchone()
        if not row:
            return None
        invoice = dict(row)
        lines = self.db.execute(
            "SELECT * FROM outgoing_invoice_line WHERE invoice_id=? ORDER BY sort_order, line_id",
            (invoice_id,),
        ).fetchall()
        versions = self.db.execute(
            "SELECT * FROM outgoing_invoice_version WHERE invoice_id=? ORDER BY version DESC",
            (invoice_id,),
        ).fetchall()
        invoice["lines"] = [dict(r) for r in lines]
        invoice["versions"] = [dict(r) for r in versions]
        return invoice

    def create(
        self,
        *,
        project_id: int,
        customer_name: str,
        customer_email: str | None,
        customer_address: str | None,
        currency: str,
        vat_rate: float,
        discount_rate: float,
        notes: str | None,
        issue_date: str | None,
        due_date: str | None,
        created_by: int | None,
    ) -> int:
        now = _utcnow_iso()
        cur = self.db.cursor()
        cur.execute(
            """
            INSERT INTO outgoing_invoice (
              project_id, status, invoice_number,
              customer_name, customer_email, customer_address,
              currency, vat_rate, discount_rate, notes,
              issue_date, due_date,
              locked_at, created_by, created_at, updated_at,
              current_version, total_net, total_vat, total_gross,
              pdf_relpath, sent_at, paid_at, cancelled_at
            ) VALUES (
              ?, 'draft', NULL,
              ?, ?, ?,
              ?, ?, ?, ?,
              ?, ?,
              NULL, ?, ?, ?,
              0, 0, 0, 0,
              NULL, NULL, NULL, NULL
            )
            """,
            (
                project_id,
                customer_name,
                customer_email,
                customer_address,
                currency,
                float(vat_rate),
                float(discount_rate),
                notes,
                issue_date,
                due_date,
                created_by,
                now,
                now,
            ),
        )
        self.db.commit()
        invoice_id = int(cur.lastrowid)
        invoice_number = f"INV-{datetime.now(UTC).year}-{invoice_id:05d}"
        self.db.execute("UPDATE outgoing_invoice SET invoice_number=? WHERE invoice_id=?", (invoice_number, invoice_id))
        self.db.commit()
        return invoice_id

    def replace_lines(self, invoice_id: int, lines: Iterable[dict[str, Any]]):
        self.db.execute("DELETE FROM outgoing_invoice_line WHERE invoice_id=?", (invoice_id,))
        for idx, ln in enumerate(lines):
            self.db.execute(
                """
                INSERT INTO outgoing_invoice_line (
                  invoice_id, line_type, source_id, description,
                  quantity, unit, unit_price, vat_rate, sort_order
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    invoice_id,
                    ln.get("line_type") or "manual",
                    ln.get("source_id"),
                    (ln.get("description") or "").strip(),
                    float(ln.get("quantity") or 0),
                    (ln.get("unit") or "").strip(),
                    float(ln.get("unit_price") or 0),
                    float(ln.get("vat_rate") or 0),
                    idx,
                ),
            )
        self.db.commit()

    def update_header(
        self,
        invoice_id: int,
        *,
        customer_name: str,
        customer_email: str | None,
        customer_address: str | None,
        currency: str,
        vat_rate: float,
        discount_rate: float,
        notes: str | None,
        issue_date: str | None,
        due_date: str | None,
        total_net: float,
        total_vat: float,
        total_gross: float,
        pdf_relpath: str | None,
        current_version: int,
    ):
        now = _utcnow_iso()
        self.db.execute(
            """
            UPDATE outgoing_invoice
               SET customer_name=?,
                   customer_email=?,
                   customer_address=?,
                   currency=?,
                   vat_rate=?,
                   discount_rate=?,
                   notes=?,
                   issue_date=?,
                   due_date=?,
                   total_net=?,
                   total_vat=?,
                   total_gross=?,
                   pdf_relpath=?,
                   current_version=?,
                   updated_at=?
             WHERE invoice_id=?
            """,
            (
                customer_name,
                customer_email,
                customer_address,
                currency,
                float(vat_rate),
                float(discount_rate),
                notes,
                issue_date,
                due_date,
                float(total_net),
                float(total_vat),
                float(total_gross),
                pdf_relpath,
                int(current_version),
                now,
                invoice_id,
            ),
        )
        self.db.commit()

    def add_version(
        self,
        invoice_id: int,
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
            INSERT INTO outgoing_invoice_version (
              invoice_id, version, snapshot_json, pdf_relpath, pdf_sha256, created_by, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                invoice_id,
                int(version),
                json.dumps(snapshot, ensure_ascii=False, separators=(",", ":")),
                pdf_relpath,
                pdf_sha256,
                created_by,
                now,
            ),
        )
        self.db.commit()

    def set_status(
        self,
        invoice_id: int,
        *,
        status: str,
        locked_at: str | None = None,
        sent_at: str | None = None,
        paid_at: str | None = None,
        cancelled_at: str | None = None,
    ):
        now = _utcnow_iso()
        self.db.execute(
            """
            UPDATE outgoing_invoice
               SET status=?,
                   locked_at=?,
                   sent_at=?,
                   paid_at=?,
                   cancelled_at=?,
                   updated_at=?
             WHERE invoice_id=?
            """,
            (status, locked_at, sent_at, paid_at, cancelled_at, now, invoice_id),
        )
        self.db.commit()
