from dao.case_dao import CaseDAO
from services.audit_service import AuditService


class CaseService:
    def __init__(self, db, actor_user_id=None):
        self.db = db
        self.dao = CaseDAO(db)
        self.audit = AuditService(db)
        self.actor_user_id = actor_user_id

    def list(self):
        return [dict(r) for r in self.dao.list()]

    def get(self, case_id):
        row = self.dao.get(case_id)
        return dict(row) if row else None

    def create(self, payload):
        case_id = self.dao.create(payload)
        self.audit.log(self.actor_user_id, "case", case_id, "create", payload)
        return self.get(case_id)

    def update(self, case_id, payload):
        self.dao.update(case_id, payload)
        self.audit.log(self.actor_user_id, "case", case_id, "update", payload)
        return self.get(case_id)

    def delete(self, case_id):
        self.dao.delete(case_id)
        self.audit.log(self.actor_user_id, "case", case_id, "delete", {})
