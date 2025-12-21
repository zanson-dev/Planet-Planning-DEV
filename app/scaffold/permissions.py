from flask import session


def user_roles():
    # Example: store roles in session like ["USER"] or ["ADMIN"]
    roles = session.get("roles")
    if not roles:
        user = session.get("user") or {}
        roles = user.get("roles")
    roles = roles or ["USER"]
    return {str(r).upper() for r in roles}

def is_allowed(item, roles: set[str]) -> bool:
    required = set(item.get("roles", []))
    return not required or bool(roles & required)

def filter_nav(items, roles):
    out = []
    for it in items:
        if not is_allowed(it, roles):
            continue
        it2 = dict(it)
        if "children" in it2 and it2["children"]:
            it2["children"] = filter_nav(it2["children"], roles)
            # Optional: if parent becomes empty, hide it
            if not it2["children"] and not it2.get("route"):
                continue
        out.append(it2)
    return out
