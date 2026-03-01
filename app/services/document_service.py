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
        document_id = self.dao.create(payload)
        self.audit.log(self.actor_user_id, "document", document_id, "create", payload)
        return self.get(document_id)

    def update(self, document_id, payload):
        self.dao.update(document_id, payload)
        self.audit.log(self.actor_user_id, "document", document_id, "update", payload)
        return self.get(document_id)

    def delete(self, document_id):
        self.dao.delete(document_id)
        self.audit.log(self.actor_user_id, "document", document_id, "delete", {})
