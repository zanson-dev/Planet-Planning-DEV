from flask import session

def login_session(user_dict):
    session["user"] = user_dict

def logout_session():
    session.pop("user", None)

def current_user():
    return session.get("user")