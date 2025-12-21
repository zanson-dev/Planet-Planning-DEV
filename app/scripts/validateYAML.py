class NavError(ValueError):
    pass

def validate_item(item, path="sidebar"):
    if not isinstance(item, dict):
        raise NavError(f"{path}: item must be a dict")

    # Required basics
    for k in ("id", "label", "icon"):
        if not item.get(k):
            raise NavError(f"{path}.{item.get('id','<missing-id>')}: missing '{k}'")

    # Route rules
    route = item.get("route")
    if route is not None:
        if not isinstance(route, str):
            raise NavError(f"{path}.{item['id']}: route must be string")
        if not route.startswith("/"):
            raise NavError(f"{path}.{item['id']}: route must start with '/' (got '{route}')")

    # children rules
    children = item.get("children")
    if children is not None:
        if not isinstance(children, list):
            raise NavError(f"{path}.{item['id']}: children must be a list")
        # recommend: parent with children should not have route unless explicitly intended
        # (if you DO want parent route, enforce a flag like 'parent_navigates: true')
        if route and not item.get("parent_navigates", False):
            raise NavError(
                f"{path}.{item['id']}: has children and route. "
                f"Remove route or set parent_navigates: true"
            )
        for i, ch in enumerate(children):
            validate_item(ch, f"{path}.{item['id']}.children[{i}]")

def validate_nav(nav):
    if "settings" not in nav or "sidebar" not in nav:
        raise NavError("navigation.yaml must contain 'settings' and 'sidebar'")
    if not isinstance(nav["sidebar"], list):
        raise NavError("sidebar must be a list")

    ids = set()
    def collect_ids(items, p="sidebar"):
        for it in items:
            _id = it.get("id")
            if _id in ids:
                raise NavError(f"Duplicate id '{_id}' found at {p}")
            ids.add(_id)
            if it.get("children"):
                collect_ids(it["children"], f"{p}.{_id}.children")

    for i, item in enumerate(nav["sidebar"]):
        validate_item(item, f"sidebar[{i}]")
    collect_ids(nav["sidebar"])
