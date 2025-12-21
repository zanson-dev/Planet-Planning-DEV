from flask import render_template, request, session

from scaffold.navigation import get_filtered_navigation
from scaffold.router_utils import _is_scaffold_exempt_path

def register_scaffold_router(app):

    @app.before_request
    def scaffold_router():
        roles = set(session.get("roles", ["USER"]))
        # If a panel is fetching content, allow the real route to handle it.
        if request.headers.get("X-Scaffold-Fragment") == "1":
            return None
        if request.method != "GET":
            return None
        if _is_scaffold_exempt_path(request.path):
            return None
        if not session.get("user"):
            return None
        # Only intercept real navigations (avoid breaking fetch/XHR that happens to accept HTML).
        if request.headers.get("X-Requested-With") in {"fetch", "XMLHttpRequest"}:
            return None
        sec_mode = (request.headers.get("Sec-Fetch-Mode") or "").lower()
        if sec_mode and sec_mode != "navigate":
            return None
        if (request.headers.get("Accept") or "").strip() == "*/*":
            return None
        if request.accept_mimetypes.best_match(["text/html", "application/json"]) != "text/html":
            return None
        return render_template("scaffold_shell.html", navigation=get_filtered_navigation())


