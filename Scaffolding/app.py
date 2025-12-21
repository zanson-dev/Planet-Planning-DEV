from __future__ import annotations

import os
from typing import Any, Dict, Iterable, Tuple

import yaml
from flask import Flask, abort, jsonify, render_template, request


def _load_navigation_config(config_path: str) -> Dict[str, Any]:
    with open(config_path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f) or {}

    if not isinstance(data, dict) or "sidebar" not in data or not isinstance(data["sidebar"], list):
        raise ValueError("navigation.yaml must be a mapping with a 'sidebar' list")

    if "settings" in data and not isinstance(data["settings"], dict):
        raise ValueError("'settings' must be a mapping if provided")

    return data


def _iter_nav_items(items: Iterable[Dict[str, Any]]) -> Iterable[Dict[str, Any]]:
    for item in items:
        yield item
        children = item.get("children") or []
        if children:
            if not isinstance(children, list):
                raise ValueError(f"children for item '{item.get('id')}' must be a list")
            yield from _iter_nav_items(children)


def _validate_navigation(data: Dict[str, Any]) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    sidebar = data["sidebar"]

    by_id: Dict[str, Dict[str, Any]] = {}
    by_route: Dict[str, Dict[str, Any]] = {}

    for item in _iter_nav_items(sidebar):
        if not isinstance(item, dict):
            raise ValueError("sidebar entries must be mappings")

        item_id = item.get("id")
        if not item_id or not isinstance(item_id, str):
            raise ValueError("each sidebar item must have a string 'id'")

        if item_id in by_id:
            raise ValueError(f"duplicate sidebar item id: {item_id}")

        label = item.get("label")
        if not label or not isinstance(label, str):
            raise ValueError(f"sidebar item '{item_id}' must have a string 'label'")

        icon = item.get("icon")
        if not icon or not isinstance(icon, str):
            raise ValueError(f"sidebar item '{item_id}' must have a string 'icon'")

        permissions = item.get("permissions")
        if permissions is not None:
            if not isinstance(permissions, list) or any(not isinstance(p, str) or not p for p in permissions):
                raise ValueError(f"sidebar item '{item_id}' permissions must be a list of non-empty strings")

        route = item.get("route")
        fragment = item.get("fragment")
        children = item.get("children") or []

        is_parent = bool(children)
        if is_parent:
            if route is not None or fragment is not None:
                raise ValueError(
                    f"sidebar item '{item_id}' has children so it must not define route/fragment"
                )
        else:
            if not isinstance(route, str) or not route.startswith("/"):
                raise ValueError(f"sidebar item '{item_id}' must define a route starting with '/'")
            if not isinstance(fragment, str) or "/" in fragment or ".." in fragment:
                raise ValueError(f"sidebar item '{item_id}' must define a safe fragment filename")
            if route in by_route:
                raise ValueError(
                    f"duplicate route '{route}' used by '{item_id}' and '{by_route[route]['id']}'"
                )
            by_route[route] = item

        by_id[item_id] = item

    return by_id, by_route


def register_scaffolding(
    app: Flask,
    *,
    config_path: str,
    url_prefix: str = "",
    shell_template: str = "base.html",
    get_permissions=None,
) -> Dict[str, Any]:
    """
    Register the YAML-driven sidebar + workspace shell on an existing Flask app.

    - `config_path`: path to `navigation.yaml`
    - `url_prefix`: mount point (e.g. "/ui"); keep "" for root
    - `shell_template`: Jinja template for the app shell
    """

    nav_config = _load_navigation_config(config_path)
    by_id, by_route = _validate_navigation(nav_config)
    fragment_to_item = {
        item["fragment"]: item for item in by_id.values() if isinstance(item.get("fragment"), str)
    }

    prefix = (url_prefix or "").rstrip("/")
    endpoint_ns = prefix.strip("/").replace("/", "_").replace("-", "_")
    endpoint_ns = endpoint_ns + "_" if endpoint_ns else ""

    def _current_permissions():
        if callable(get_permissions):
            perms = get_permissions()
            if isinstance(perms, (set, list, tuple)):
                return {str(p) for p in perms}
        return set()

    def _has_access(item: Dict[str, Any], user_perms: set) -> bool:
        required = item.get("permissions")
        if not required:
            return True
        return any(p in user_perms for p in required)

    def _filter_sidebar(items: Iterable[Dict[str, Any]], user_perms: set) -> list:
        filtered = []
        for item in items:
            children = item.get("children") or []
            if children:
                if not _has_access(item, user_perms):
                    continue
                kept_children = _filter_sidebar(children, user_perms)
                if not kept_children:
                    continue
                copy_item = dict(item)
                copy_item["children"] = kept_children
                filtered.append(copy_item)
            else:
                if _has_access(item, user_perms):
                    filtered.append(item)
        return filtered

    def _p(path: str) -> str:
        if not prefix:
            return path
        if not path.startswith("/"):
            path = "/" + path
        return prefix + path

    def render_shell() -> str:
        user_perms = _current_permissions()
        filtered = dict(nav_config)
        filtered["sidebar"] = _filter_sidebar(nav_config["sidebar"], user_perms)
        return render_template(shell_template, navigation=filtered)

    app.add_url_rule(_p("/"), endpoint=f"{endpoint_ns}index", view_func=render_shell)
    app.add_url_rule(
        _p("/config/navigation"),
        endpoint=f"{endpoint_ns}config_navigation",
        view_func=lambda: jsonify(
            dict(nav_config, sidebar=_filter_sidebar(nav_config["sidebar"], _current_permissions()))
        ),  # type: ignore[no-any-return]
    )

    def render_fragment(fragment_name: str) -> str:
        item = fragment_to_item.get(fragment_name)
        if not item:
            abort(404)
        if not _has_access(item, _current_permissions()):
            abort(403)
        return render_template(f"fragments/{fragment_name}", navigation=nav_config)

    app.add_url_rule(
        _p("/fragment/<path:fragment_name>"),
        endpoint=f"{endpoint_ns}fragment",
        view_func=render_fragment,
    )

    for route, item in by_route.items():
        endpoint = f"{endpoint_ns}page_{item['id']}"
        def _make_view(item_ref: Dict[str, Any]):  # noqa: B023
            def _view() -> str:
                if not _has_access(item_ref, _current_permissions()):
                    abort(403)
                return render_shell()

            return _view

        app.add_url_rule(_p(route), endpoint=endpoint, view_func=_make_view(item), methods=["GET"])

    @app.errorhandler(404)
    def not_found(_err):  # type: ignore[no-untyped-def]
        if request.accept_mimetypes.accept_html:
            return render_shell(), 404
        return {"error": "not found"}, 404

    return nav_config


def create_app() -> Flask:
    app = Flask(__name__, static_folder="static", template_folder="templates")
    config_path = os.path.join(os.path.dirname(__file__), "config", "navigation.yaml")
    register_scaffolding(app, config_path=config_path)
    return app


if __name__ == "__main__":
    debug = os.environ.get("FLASK_DEBUG", "").strip() in {"1", "true", "True", "yes"}
    create_app().run(host="127.0.0.1", port=5000, debug=debug)
