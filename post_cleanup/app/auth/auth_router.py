from flask import Blueprint, request, redirect, render_template
from auth_service import login_user, register_user
from session import login_session, logout_session
from context_engine import render_page

auth = Blueprint("auth", __name__)


# -------------------------------------------------------------
# Login
# -------------------------------------------------------------
@auth.route("/auth/login", methods=["GET", "POST"])
def login_route():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        user = login_user(username, password)
        if user:
            login_session(user)
            return redirect("/")

        return render_page("login.html", error="Fel användarnamn eller lösenord")

    return render_page("login.html")


# -------------------------------------------------------------
# Register
# -------------------------------------------------------------
@auth.route("/register", methods=["GET", "POST"])
def register_route():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        register_user(username, password)
        return redirect("/login")

    return render_page("register.html")


# -------------------------------------------------------------
# Logout
# -------------------------------------------------------------
@auth.route("/logout")
def logout_route():
    logout_session()
    return redirect("/login")