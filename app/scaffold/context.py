from datetime import datetime
from flask import current_app, request, session

from scaffold.diagnostics import record_current_warning


def _build_demo_mode():
    user = session.get("user") or {}
    username = str(user.get("username") or "").strip()
    is_demo_user = bool(username) and username.startswith("demo_")
    if not is_demo_user:
        return {"enabled": False, "username": username, "links": []}

    feature_flags = {
        "dashboards": bool(current_app.config.get("FEATURE_DASHBOARDS_ENABLED", True)),
        "invoices": bool(current_app.config.get("FEATURE_INVOICES_ENABLED", True)),
        "clients": bool(current_app.config.get("FEATURE_CLIENTS_ENABLED", True)),
    }
    links = [
        {"label": "Projekt", "href": "/project"},
        {"label": "HR", "href": "/hr"},
    ]
    if feature_flags["dashboards"]:
        links.append({"label": "Dashboards", "href": "/dashboards"})
    if feature_flags["clients"]:
        links.extend(
            [
                {"label": "Klienter", "href": "/clients"},
                {"label": "Företag", "href": "/companies"},
            ]
        )
    if feature_flags["invoices"]:
        links.append({"label": "Fakturor", "href": "/invoices/outgoing"})

    return {
        "enabled": True,
        "username": username,
        "title": "Demoläge aktivt",
        "subtitle": "Snabbvägar till de seedade kärnflödena för demo och verifiering.",
        "hint": "Rekommenderad ordning: Projekt, HR, Dashboards, Klienter/Företag, Fakturor.",
        "links": links,
    }


def _first_route(item: dict) -> str | None:
    route = str(item.get("route") or "").strip()
    if route:
        return route
    for child in item.get("children") or []:
        resolved = _first_route(child)
        if resolved:
            return resolved
    return None


def _flatten_routes(item: dict) -> list[str]:
    routes: list[str] = []
    route = str(item.get("route") or "").strip()
    if route:
        routes.append(route)
    for child in item.get("children") or []:
        routes.extend(_flatten_routes(child))
    return routes


def _normalize_match_path(path: str) -> str:
    return path.split("?", 1)[0].rstrip("/") or "/"


def _route_is_active(current_path: str, candidate: str) -> bool:
    normalized_current = _normalize_match_path(current_path)
    normalized_candidate = _normalize_match_path(candidate)
    if normalized_current == normalized_candidate:
        return True
    if normalized_candidate != "/" and normalized_current.startswith(normalized_candidate + "/"):
        return True
    return False


def _build_header_navigation():
    if not session.get("user"):
        return {"primary": [], "secondary": []}

    try:
        from scaffold.navigation import get_filtered_navigation

        nav = get_filtered_navigation()
        sidebar = nav.get("sidebar") or []
    except Exception as exc:
        record_current_warning("RUNTIME_WARNINGS", "scaffold_context", exc)
        current_app.logger.warning("[ScaffoldContext] Failed to build header navigation: %s", exc)
        return {"primary": [], "secondary": []}

    priority = {
        "projects": 100,
        "time": 90,
        "dashboards": 80,
        "manage_clients": 70,
        "invoices": 60,
        "human_resources": 50,
        "config": 10,
        "home": 0,
    }
    current_path = request.path
    primary = []
    secondary = []

    for item in sidebar:
        item_id = str(item.get("id") or "").strip()
        href = _first_route(item)
        if not href:
            continue

        children = []
        for child in item.get("children") or []:
            child_href = _first_route(child)
            if not child_href:
                continue
            children.append(
                {
                    "label": child.get("label") or child.get("id") or child_href,
                    "href": child_href,
                    "active": _route_is_active(current_path, child_href),
                }
            )

        known_routes = _flatten_routes(item)
        active = any(_route_is_active(current_path, route) for route in known_routes) or _route_is_active(
            current_path, href
        )
        entry = {
            "id": item_id,
            "label": item.get("label") or item_id or href,
            "href": href,
            "active": active,
            "children": children[:4],
        }

        if item_id in {"config", "home"}:
            secondary.append(entry)
        else:
            primary.append(entry)

    primary.sort(key=lambda item: -priority.get(item["id"], 1))
    secondary.sort(key=lambda item: -priority.get(item["id"], 1))
    return {"primary": primary[:6], "secondary": secondary}


def register_context_processors(app):

    @app.context_processor
    def inject_globals():
        try:
            enabled = bool(current_app.config.get("LOGGING_ENABLED", True)) and bool(
                current_app.config.get("UI_EVENT_LOGGING_ENABLED", True)
            )
            if not session.get("user"):
                enabled = False
        except Exception as exc:
            record_current_warning("RUNTIME_WARNINGS", "scaffold_context", exc)
            current_app.logger.warning("[ScaffoldContext] Failed to build app_logger_ui context: %s", exc)
            enabled = False
        return {
            "current_year": datetime.now().year,
            "app_logger_ui": {
                "enabled": enabled,
                "endpoint": "/api/log/ui",
                "flushIntervalMs": 5000,
                "maxQueue": 50,
            },
            "feature_flags": {
                "dashboards": bool(current_app.config.get("FEATURE_DASHBOARDS_ENABLED", True)),
                "invoices": bool(current_app.config.get("FEATURE_INVOICES_ENABLED", True)),
                "logging": bool(current_app.config.get("FEATURE_LOGGING_ENABLED", True)),
                "ppp": bool(current_app.config.get("FEATURE_PPP_ENABLED", True)),
                "clients": bool(current_app.config.get("FEATURE_CLIENTS_ENABLED", True)),
            },
            "demo_mode": _build_demo_mode(),
            "header_navigation": _build_header_navigation(),
        }
