from __future__ import annotations

from datetime import datetime

from flask import abort

from dao.document_dao import DocumentDAO
from services.audit_service import AuditService


class DocumentService:
    def __init__(self, db, actor_user_id=None):
        self.db = db
        self.dao = DocumentDAO(db)
        self.audit = AuditService(db)
        self.actor_user_id = actor_user_id

    def list(self):
        return [dict(r) for r in self.dao.list()]

    def get(self, document_id):
        row = self.dao.get(document_id)
        return dict(row) if row else None

    def create(self, payload):
        payload = self._validate_payload(payload)
        document_id = self.dao.create(payload)
        self.audit.log(self.actor_user_id, "document", document_id, "create", payload)
        return self.get(document_id)

    def update(self, document_id, payload):
        payload = self._validate_payload(payload)
        self.dao.update(document_id, payload)
        self.audit.log(self.actor_user_id, "document", document_id, "update", payload)
        return self.get(document_id)

    def delete(self, document_id):
        self.dao.delete(document_id)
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
