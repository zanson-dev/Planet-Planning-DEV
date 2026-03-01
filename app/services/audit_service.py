import json
from dao.audit_dao import AuditDAO


class AuditService:
    def __init__(self, db):
        self.db = db
        self.dao = AuditDAO(db)

    def log(self, actor_user_id, entity_type, entity_id, action, payload=None):
        payload_json = json.dumps(payload or {}, ensure_ascii=False)
        return self.dao.create(actor_user_id, entity_type, entity_id, action, payload_json)

    def list(self, limit=200):
        return [dict(r) for r in self.dao.list(limit=limit)]
