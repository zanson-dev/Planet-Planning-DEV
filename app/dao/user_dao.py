from dao.generated_daos import RoleDAO, UserRoleMapDAO


class UserDAO:
    def __init__(self, db):
        self.db = db

    def create(self, username, password_hash, email_address, role_id=None):
        """Create user and optionally attach a role via mapping table."""
        cur = self.db.cursor()
        cur.execute(
            "INSERT INTO user (username, password, email_address ) VALUES (?, ?, ?)",
            (username, password_hash, email_address))
        self.db.commit()
        user_id = cur.lastrowid

        if role_id:
            role = RoleDAO(self.db).get(role_id)
            if role:
                UserRoleMapDAO(self.db).create(user_id, role_id)

        return user_id

    def get(self, user_id):
        cur = self.db.cursor()
        cur.execute("SELECT * FROM user WHERE user_id = ?", (user_id,))
        return cur.fetchone()

    def all(self):
        cur = self.db.cursor()
        cur.execute("SELECT * FROM user ORDER BY username")
        return cur.fetchall()

    def get_by_username(self, username):
        cur = self.db.cursor()
        cur.execute("SELECT * FROM user WHERE username = ?", (username,))
        return cur.fetchone()
    
    def get_by_email(self, email):
        cur = self.db.cursor()
        cur.execute("SELECT * FROM user WHERE email_address = ?", (email,))
        return cur.fetchone()

    def update_role(self, user_id, role):
        raise NotImplementedError("Role is managed via role tables; no role column on user.")
