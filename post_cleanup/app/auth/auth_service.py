import json
from context_engine import get_context
from dao.user_dao import UserDAO
from .hash import hash_password, verify_password


def login_user(username: str, raw_password: str):
    db = get_context("db")
    dao = UserDAO(db)
    user = dao.get_by_username(username)

    if not user:
        return None

    if verify_password(raw_password, user["password"]):
        return dict(user)  # convert sqlite row → dict

    return None


def register_user(username: str, raw_password: str, role="user"):
    db = get_context("db")
    dao = UserDAO(db)

    hashed = hash_password(raw_password)
    user_id = dao.create(username, hashed, role)
    return user_id


# -------------------------------------------------------------
# Permissions
# -------------------------------------------------------------

def has_permission(user, permission: str) -> bool:
    try:
        perms = json.loads(user.get("permissions", "[]"))
    except:
        perms = []
    return permission in perms


def add_permission(user_id: int, permission: str):
    db = get_context("db")
    dao = UserDAO(db)
    user = dao.get(user_id)

    perms = json.loads(user["permissions"])
    if permission not in perms:
        perms.append(permission)

    dao.set_permissions(user_id, json.dumps(perms))


def remove_permission(user_id: int, permission: str):
    db = get_context("db")
    dao = UserDAO(db)
    user = dao.get(user_id)

    perms = json.loads(user["permissions"])
    if permission in perms:
        perms.remove(permission)

    dao.set_permissions(user_id, json.dumps(perms))