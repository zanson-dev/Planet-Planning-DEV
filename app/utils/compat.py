"""Compatibility helpers for legacy admin/HR payloads."""


def normalize_role_payload(payload):
    return {
        "role_name": payload.get("role_name") or payload.get("name"),
        "role_description": payload.get("role_description") or payload.get("description"),
    }


def normalize_permission_payload(payload):
    return {
        "permission_name": payload.get("permission_name") or payload.get("name"),
        "permission_description": payload.get("permission_description") or payload.get("description"),
        "group_id": payload.get("group_id") or payload.get("permission_group_id"),
    }
