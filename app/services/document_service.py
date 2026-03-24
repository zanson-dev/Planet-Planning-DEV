from __future__ import annotations

from datetime import datetime

from flask import abort

<<<<<<< Updated upstream
=======
from dao.document_dao import DocumentDAO
>>>>>>> Stashed changes
from services.audit_service import AuditService


class DocumentService:
    def __init__(self, db, actor_user_id=None):
        self.db = db
        self.audit = AuditService(db)
        self.actor_user_id = actor_user_id
        self._ensure_table()

    def _ensure_table(self):
        self.db.execute(
            """
            CREATE TABLE IF NOT EXISTS hr_document (
                document_id INTEGER PRIMARY KEY,
                employee_id INTEGER,
                file_name TEXT NOT NULL,
                file_path TEXT NOT NULL,
                category TEXT,
                visibility TEXT,
                uploaded_by TEXT,
                uploaded_at TEXT
            )
            """
        )
        columns = {row[1] for row in self.db.execute("PRAGMA table_info(hr_document)").fetchall()}
        if "category" not in columns:
            self.db.execute("ALTER TABLE hr_document ADD COLUMN category TEXT")
        self.db.commit()

    def list(self):
        rows = self.db.execute(
            """
            SELECT document_id, employee_id, file_name, file_path, category, visibility, uploaded_by, uploaded_at
              FROM hr_document
             ORDER BY document_id DESC
            """
        ).fetchall()
        return [dict(r) for r in rows]

    def get(self, document_id):
        row = self.db.execute(
            """
            SELECT document_id, employee_id, file_name, file_path, category, visibility, uploaded_by, uploaded_at
              FROM hr_document
             WHERE document_id=?
            """,
            (document_id,),
        ).fetchone()
        return dict(row) if row else None

    def create(self, payload):
        payload = self._validate_payload(payload)
<<<<<<< Updated upstream
        cur = self.db.cursor()
        cur.execute(
            """
            INSERT INTO hr_document (
                employee_id, file_name, file_path, category, visibility, uploaded_by, uploaded_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                payload["employee_id"],
                payload["file_name"],
                payload["file_path"],
                payload["category"],
                payload["visibility"],
                payload["uploaded_by"],
                payload["uploaded_at"],
            ),
        )
        self.db.commit()
        document_id = int(cur.lastrowid)
=======
        document_id = self.dao.create(payload)
>>>>>>> Stashed changes
        self.audit.log(self.actor_user_id, "document", document_id, "create", payload)
        return self.get(document_id)

    def update(self, document_id, payload):
        payload = self._validate_payload(payload)
<<<<<<< Updated upstream
        self.db.execute(
            """
            UPDATE hr_document
               SET employee_id=?, file_name=?, file_path=?, category=?, visibility=?, uploaded_by=?, uploaded_at=?
             WHERE document_id=?
            """,
            (
                payload["employee_id"],
                payload["file_name"],
                payload["file_path"],
                payload["category"],
                payload["visibility"],
                payload["uploaded_by"],
                payload["uploaded_at"],
                document_id,
            ),
        )
        self.db.commit()
=======
        self.dao.update(document_id, payload)
>>>>>>> Stashed changes
        self.audit.log(self.actor_user_id, "document", document_id, "update", payload)
        return self.get(document_id)

    def delete(self, document_id):
        self.db.execute("DELETE FROM hr_document WHERE document_id=?", (document_id,))
        self.db.commit()
        self.audit.log(self.actor_user_id, "document", document_id, "delete", {})

    @staticmethod
    def _validate_payload(payload):
        employee_id_raw = str(payload.get("employee_id") or "").strip()
        employee_id = None
        if employee_id_raw:
            try:
                employee_id = int(employee_id_raw)
            except Exception:
                abort(400, "Invalid employee_id")
            if employee_id <= 0:
                abort(400, "Invalid employee_id")

        file_name = str(payload.get("file_name") or "").strip()
        if not file_name:
            abort(400, "file_name is required")
        if len(file_name) > 255:
            abort(400, "file_name too long")
        if any(separator in file_name for separator in ("/", "\\")):
            abort(400, "file_name must not contain path separators")

        file_path = str(payload.get("file_path") or "").strip()
        if not file_path:
            abort(400, "file_path is required")
        if len(file_path) > 512:
            abort(400, "file_path too long")
        if any(ord(char) < 32 for char in file_path):
            abort(400, "file_path contains invalid characters")

        category = str(payload.get("category") or "").strip() or None
        if category and len(category) > 80:
            abort(400, "category too long")

        visibility = str(payload.get("visibility") or "").strip() or None
        if visibility and visibility not in {"private", "team", "company", "public"}:
            abort(400, "Invalid visibility")

        uploaded_by = str(payload.get("uploaded_by") or "").strip() or None
        if uploaded_by and len(uploaded_by) > 120:
            abort(400, "uploaded_by too long")

        uploaded_at = str(payload.get("uploaded_at") or "").strip() or None
        if uploaded_at:
            try:
                datetime.strptime(uploaded_at, "%Y-%m-%d")
            except ValueError:
                abort(400, "Invalid uploaded_at")

        return {
            "employee_id": employee_id,
            "file_name": file_name,
            "file_path": file_path,
            "category": category,
            "visibility": visibility,
            "uploaded_by": uploaded_by,
            "uploaded_at": uploaded_at,
        }
