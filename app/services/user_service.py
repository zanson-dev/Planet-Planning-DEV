import bcrypt
from dao.generated_daos import RoleDAO, UserRoleMapDAO
from dao.user_dao import UserDAO


class UserService:

    def __init__(self, db):
        self.db = db
        self.dao = UserDAO(db)

    # -----------------------------
    #  REGISTER USER
    # -----------------------------
    def register(self, username: str, password: str, email_address: str, role_id: int | None = None):
        # Check if exists
        if self.dao.get_by_username(username):
            raise ValueError("Username already exists")
        if self.dao.get_by_email(email_address):
            raise ValueError("Email already exists")
  

        # Hash password
        hashed = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt())

        # Save user and attach role via mapping table if provided
        self.dao.create(username, hashed.decode("utf-8"), email_address, role_id)

        return True

    # -----------------------------
    #  LOGIN USER
    # -----------------------------
    def login(self, username: str, password: str):
        user = self.dao.get_by_username(username)

        if not user:
            return None

        stored_hash = user.get("password") if isinstance(user, dict) else user["password"]
        if not stored_hash:
            return None

        # Validate password
        try:
            print(stored_hash)
            if bcrypt.checkpw(password.encode("utf-8"), stored_hash.encode("utf-8")):
                print(user)
                user_dict = dict(user)
                user_dict["roles"] = self.get_roles(user_dict.get("user_id"))
                return user_dict
        except ValueError:
            # Stored hash is malformed
            return None

        return None

    def get_roles(self, user_id: int | None):
        if not user_id:
            return ["USER"]

        rows = self.db.execute(
            """
            SELECT r.role_name
              FROM user_role_map urm
              JOIN role r ON r.role_id = urm.role_id
             WHERE urm.user_id=?
            """,
            (user_id,),
        ).fetchall()

        roles = []
        for r in rows or []:
            try:
                name = r["role_name"]
            except Exception:
                name = r[0] if r else None
            if not name:
                continue
            norm = str(name).strip().upper()
            if norm == "ADMIN":
                roles.append("ADMIN")
            elif norm == "USER":
                roles.append("USER")
            else:
                roles.append(norm)

        roles = sorted(set(roles))
        return roles or ["USER"]

    # -----------------------------
    #  LOGOUT (remove from session)
    # -----------------------------
    def logout(self, session):
        session.clear()
        return True

    # -----------------------------
    #  GET USER BY ID
    # -----------------------------
    def get_user(self, user_id: int):
        return self.dao.get(user_id)

    # -----------------------------
    #  GET USER BY USERNAME
    # -----------------------------
    def get_by_username(self, username: str):
        return self.dao.get_by_username(username)

    # -----------------------------
    #  UPDATE USER ROLE
    # -----------------------------
    def assign_role(self, acting_user, target_user_id: int, role_id: int):
        # enforce admin gate
        if not acting_user or acting_user.get("role_name") != "admin":
            raise PermissionError("Only admin can assign roles")
        role = RoleDAO(self.db).get(role_id)
        if not role:
            raise ValueError("Role not found")
        UserRoleMapDAO(self.db).create(target_user_id, role_id)
        return True

    # -----------------------------
    #  VALIDATE SESSION
    # -----------------------------
    def is_logged_in(self, session):
        return "user" in session

    def current_user(self, session):
        return session.get("user")
