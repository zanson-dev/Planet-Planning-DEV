from dao.time_dao import TimeDAO
from services.audit_service import AuditService


class TimeService:
    def __init__(self, db, actor_user_id=None):
        self.db = db
        self.dao = TimeDAO(db)
        self.audit = AuditService(db)
        self.actor_user_id = actor_user_id

    def list(self):
        return [dict(r) for r in self.dao.list()]

    def get(self, time_id):
        row = self.dao.get(time_id)
        return dict(row) if row else None

    def create(self, payload):
        time_id = self.dao.create(payload)
        self.audit.log(self.actor_user_id, "time_entry", time_id, "create", payload)
        return self.get(time_id)

    def update(self, time_id, payload):
        self.dao.update(time_id, payload)
        self.audit.log(self.actor_user_id, "time_entry", time_id, "update", payload)
        return self.get(time_id)

    def delete(self, time_id):
        self.dao.delete(time_id)
        self.audit.log(self.actor_user_id, "time_entry", time_id, "delete", {})
