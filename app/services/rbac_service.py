from dao.rbac_dao import RbacDAO
from services.audit_service import AuditService


class RbacService:
    def __init__(self, db, actor_user_id=None):
        self.db = db
        self.dao = RbacDAO(db)
        self.audit = AuditService(db)
        self.actor_user_id = actor_user_id

    def list_roles(self):
        return [dict(r) for r in self.dao.list_roles()]

    def create_role(self, name, description=None):
        role_id = self.dao.create_role(name, description)
        self.audit.log(self.actor_user_id, "role", role_id, "create", {"name": name})
        return self.dao.get_role(role_id)

    def update_role(self, role_id, name, description=None):
        self.dao.update_role(role_id, name, description)
        self.audit.log(self.actor_user_id, "role", role_id, "update", {"name": name})
        return self.dao.get_role(role_id)

    def delete_role(self, role_id):
        self.dao.delete_role(role_id)
        self.audit.log(self.actor_user_id, "role", role_id, "delete", {})

    def list_permission_groups(self):
        return [dict(r) for r in self.dao.list_permission_groups()]

    def create_permission_group(self, name, description=None):
        group_id = self.dao.create_permission_group(name, description)
        self.audit.log(self.actor_user_id, "permission_group", group_id, "create", {"name": name})
        return group_id

    def list_permissions(self):
        return [dict(r) for r in self.dao.list_permissions()]

    def create_permission(self, name, description=None, group_id=None):
        permission_id = self.dao.create_permission(name, description, group_id)
        self.audit.log(self.actor_user_id, "permission", permission_id, "create", {"name": name})
        return permission_id

    def update_permission(self, permission_id, name, description=None, group_id=None):
        self.dao.update_permission(permission_id, name, description, group_id)
        self.audit.log(self.actor_user_id, "permission", permission_id, "update", {"name": name})

    def delete_permission(self, permission_id):
        self.dao.delete_permission(permission_id)
        self.audit.log(self.actor_user_id, "permission", permission_id, "delete", {})

    def list_role_permissions(self):
        return [dict(r) for r in self.dao.list_role_permissions()]

    def replace_role_permissions(self, role_id, permission_ids):
        cleaned = sorted({int(pid) for pid in permission_ids if str(pid).isdigit()})
        self.dao.replace_role_permissions(role_id, cleaned)
        self.audit.log(self.actor_user_id, "role_permission_map", role_id, "update", {"permission_ids": cleaned})
        return cleaned

    def list_user_roles(self, user_id):
        return [dict(r) for r in self.dao.list_user_roles(user_id)]

    def assign_role_to_user(self, user_id, role_id):
        self.dao.assign_role(user_id, role_id)
        self.audit.log(self.actor_user_id, "user_role_map", user_id, "assign", {"role_id": role_id})

    def revoke_role_from_user(self, user_id, role_id):
        self.dao.revoke_role(user_id, role_id)
        self.audit.log(self.actor_user_id, "user_role_map", user_id, "revoke", {"role_id": role_id})
