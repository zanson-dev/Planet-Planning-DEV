from dao.onboarding_dao import OnboardingDAO
from services.audit_service import AuditService


class OnboardingService:
    def __init__(self, db, actor_user_id=None):
        self.db = db
        self.dao = OnboardingDAO(db)
        self.audit = AuditService(db)
        self.actor_user_id = actor_user_id

    def list_templates(self):
        return [dict(r) for r in self.dao.list_templates()]

    def get_template(self, template_id):
        row = self.dao.get_template(template_id)
        return dict(row) if row else None

    def create_template(self, payload):
        template_id = self.dao.create_template(payload)
        self.audit.log(self.actor_user_id, "onboarding_template", template_id, "create", payload)
        return self.get_template(template_id)

    def update_template(self, template_id, payload):
        self.dao.update_template(template_id, payload)
        self.audit.log(self.actor_user_id, "onboarding_template", template_id, "update", payload)
        return self.get_template(template_id)

    def delete_template(self, template_id):
        self.dao.delete_template(template_id)
        self.audit.log(self.actor_user_id, "onboarding_template", template_id, "delete", {})

    def list_items(self, template_id):
        return [dict(r) for r in self.dao.list_items(template_id)]

    def create_item(self, payload):
        item_id = self.dao.create_item(payload)
        self.audit.log(self.actor_user_id, "onboarding_item", item_id, "create", payload)
        return item_id

    def update_item(self, item_id, payload):
        self.dao.update_item(item_id, payload)
        self.audit.log(self.actor_user_id, "onboarding_item", item_id, "update", payload)

    def delete_item(self, item_id):
        self.dao.delete_item(item_id)
        self.audit.log(self.actor_user_id, "onboarding_item", item_id, "delete", {})
