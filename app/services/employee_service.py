from dao.employee_dao import EmployeeDAO
from services.audit_service import AuditService


class EmployeeService:
    def __init__(self, db, actor_user_id=None):
        self.db = db
        self.dao = EmployeeDAO(db)
        self.audit = AuditService(db)
        self.actor_user_id = actor_user_id

    def list(self):
        return [dict(r) for r in self.dao.list()]

    def get(self, employee_id):
        row = self.dao.get(employee_id)
        return dict(row) if row else None

    def create(self, payload):
        employee_id = self.dao.create(payload)
        self.audit.log(self.actor_user_id, "employee", employee_id, "create", payload)
        return self.get(employee_id)

    def update(self, employee_id, payload):
        self.dao.update(employee_id, payload)
        self.audit.log(self.actor_user_id, "employee", employee_id, "update", payload)
        return self.get(employee_id)

    def delete(self, employee_id):
        self.dao.delete(employee_id)
        self.audit.log(self.actor_user_id, "employee", employee_id, "delete", {})
