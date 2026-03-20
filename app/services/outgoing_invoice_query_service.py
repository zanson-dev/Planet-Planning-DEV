from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

from invoices.models.outgoing_invoice import OutgoingInvoiceStore
from invoices.services.storage import get_invoice_mode
from services.project_service import ProjectService


class OutgoingInvoiceQueryService:
    def __init__(self, db: Any) -> None:
        self.db = db
        self.projects = ProjectService(db)

    def list_outgoing_bundle(self) -> dict[str, Any]:
        invoices = OutgoingInvoiceStore(self.db).list()
        return {"invoices": invoices, "invoice_mode": get_invoice_mode()}

    def get_create_from_project_bundle(self, project_id: int | None) -> dict[str, Any]:
        projects = self.db.execute(
            "SELECT project_id, project, customer_id, client_id FROM project ORDER BY project_id DESC"
        ).fetchall()
        project = self.projects.get_project(project_id) if project_id else None
        customer_defaults = self._project_customer_defaults(project)
        time_entries = self.projects.get_time_entries(project_id) if project_id else []
        user_ids = sorted({int(te.get("user_id")) for te in time_entries if te.get("user_id") is not None})
        user_rate_map = self._role_rate_by_user(user_ids) if user_ids else {}

        for time_entry in time_entries:
            uid = time_entry.get("user_id")
            try:
                uid = int(uid) if uid is not None else None
            except Exception:
                uid = None
            info = user_rate_map.get(uid or -1, {"hourly_rate": 0.0, "role_names": ""})
            time_entry["hourly_rate"] = float(info.get("hourly_rate") or 0)
            time_entry["role_names"] = str(info.get("role_names") or "")
            time_entry["line_total"] = float(time_entry.get("hours") or 0) * time_entry["hourly_rate"]

        return {
            "projects": [dict(r) for r in projects],
            "project": project,
            "customer_defaults": customer_defaults,
            "time_entries": time_entries,
            "today": datetime.now(UTC).date().isoformat(),
            "invoice_mode": get_invoice_mode(),
        }

    def get_outgoing_detail_bundle(self, invoice_id: int) -> dict[str, Any] | None:
        invoice = OutgoingInvoiceStore(self.db).get(invoice_id)
        if not invoice:
            return None
        return {"invoice": invoice, "invoice_mode": get_invoice_mode()}

    def _ensure_role_pricing_table(self) -> None:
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

    def _role_rate_by_user(self, user_ids: list[int]) -> dict[int, dict[str, object]]:
        if not user_ids:
            return {}
        self._ensure_role_pricing_table()
        placeholders = ",".join("?" for _ in user_ids)
        try:
            rows = self.db.execute(
                f"""
                SELECT urm.user_id AS user_id,
                       COALESCE(MAX(erp.hourly_rate), 0) AS hourly_rate,
                       GROUP_CONCAT(DISTINCT r.role_name) AS role_names
                  FROM user_role_map urm
                  LEFT JOIN role r ON r.role_id = urm.role_id
                  LEFT JOIN economy_role_pricing erp ON erp.role_id = urm.role_id
                 WHERE urm.user_id IN ({placeholders})
                 GROUP BY urm.user_id
                """,
                tuple(int(uid) for uid in user_ids),
            ).fetchall()
        except Exception:
            return {}
        out: dict[int, dict[str, object]] = {}
        for row in rows:
            uid = int(row["user_id"])
            out[uid] = {
                "hourly_rate": float(row["hourly_rate"] or 0),
                "role_names": str(row["role_names"] or ""),
            }
        return out

    def _project_customer_defaults(self, project: dict[str, Any] | None) -> dict[str, str]:
        defaults = {
            "customer_name": "",
            "customer_email": "",
            "customer_address": "",
        }
        if not project:
            return defaults

        raw = project.get("raw") or {}
        client_id = raw.get("client_id") or project.get("client_id")
        customer_id = raw.get("customer_id") or project.get("customer_id")

        if client_id:
            try:
                client_id = int(client_id)
            except Exception:
                client_id = None

        if client_id:
            row = self.db.execute(
                """
                SELECT cl.fullname,
                       cl.email_address,
                       COALESCE(co.company_name, cl.company_name) AS company_name,
                       cl.address
                  FROM clientlist cl
                  LEFT JOIN companies co ON co.company_id = cl.company_id
                 WHERE cl.client_id=?
                """,
                (client_id,),
            ).fetchone()
            if row:
                company_name = (row["company_name"] or "").strip() if "company_name" in row.keys() else ""
                fullname = (row["fullname"] or "").strip() if "fullname" in row.keys() else ""
                defaults["customer_name"] = company_name or fullname
                defaults["customer_email"] = (row["email_address"] or "").strip() if "email_address" in row.keys() else ""
                defaults["customer_address"] = (row["address"] or "").strip() if "address" in row.keys() else ""
                return defaults

        if customer_id:
            try:
                customer_id = int(customer_id)
            except Exception:
                customer_id = None

        if customer_id:
            row = self.db.execute(
                """
                SELECT fullname, email_address, address
                  FROM customers
                 WHERE customer_id=?
                """,
                (customer_id,),
            ).fetchone()
            if row:
                defaults["customer_name"] = (row["fullname"] or "").strip() if "fullname" in row.keys() else ""
                defaults["customer_email"] = (row["email_address"] or "").strip() if "email_address" in row.keys() else ""
                defaults["customer_address"] = (row["address"] or "").strip() if "address" in row.keys() else ""

        return defaults
