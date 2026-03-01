from services.user_service import UserService
from services.audit_service import AuditService


class AuthService:
    def __init__(self, db):
        self.db = db
        self.users = UserService(db)
        self.audit = AuditService(db)

    def login(self, username, password):
        user = self.users.login(username, password)
        if user:
            self.audit.log(user.get("user_id"), "auth", user.get("user_id"), "login", {"username": username})
        else:
            self.audit.log(None, "auth", None, "login_failed", {"username": username})
        return user

    def register(self, username, password, email_address, role_id=None):
        result = self.users.register(username, password, email_address, role_id)
        self.audit.log(None, "auth", None, "register", {"email": email_address})
        return result
