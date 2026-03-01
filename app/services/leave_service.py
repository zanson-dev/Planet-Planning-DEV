from dao.leave_dao import LeaveDAO
from services.audit_service import AuditService


class LeaveService:
    def __init__(self, db, actor_user_id=None):
        self.db = db
        self.dao = LeaveDAO(db)
        self.audit = AuditService(db)
        self.actor_user_id = actor_user_id

    def list(self):
        return [dict(r) for r in self.dao.list()]

    def get(self, leave_id):
        row = self.dao.get(leave_id)
        return dict(row) if row else None

    def create(self, payload):
        leave_id = self.dao.create(payload)
        self.audit.log(self.actor_user_id, "leave", leave_id, "create", payload)
        return self.get(leave_id)

    def update(self, leave_id, payload):
        self.dao.update(leave_id, payload)
        self.audit.log(self.actor_user_id, "leave", leave_id, "update", payload)
        return self.get(leave_id)

    def delete(self, leave_id):
        self.dao.delete(leave_id)
        self.audit.log(self.actor_user_id, "leave", leave_id, "delete", {})
