from __future__ import annotations

import time


def _login_admin(client):
    with client.session_transaction() as session:
        session["user"] = {"user_id": 1, "username": "generated-admin", "roles": ["ADMIN"]}
        session["roles"] = ["ADMIN"]
        session["_roles_checked_at"] = time.time()


def test_generated_cache_route_allows_admin_fetches_json(app_instance):
    client = app_instance.test_client()
    _login_admin(client)

    response = client.get("/api/cache/")
    assert response.status_code == 200
    assert response.is_json is True


def test_generated_area_route_create_uses_refactored_helper_path(app_instance):
    client = app_instance.test_client()
    _login_admin(client)

    response = client.post(
        "/api/area/",
        json={
            "area_name": "DEMO Generated Area",
            "area_type_id": None,
            "region": "SE-AB",
            "country": "SE",
        },
    )
    assert response.status_code == 201
    payload = response.get_json()
    assert payload["area_name"] == "DEMO Generated Area"


def test_generated_cache_crud_routes_use_shared_helper_path(app_instance, monkeypatch):
    client = app_instance.test_client()
    _login_admin(client)

    import views.generated.core_views as generated_core_views

    class _StubCacheService:
        def __init__(self):
            self.rows = {
                "demo-key": {
                    "key": "demo-key",
                    "value": "before",
                    "expires": "2099-01-01T00:00:00",
                }
            }

        def all(self):
            return list(self.rows.values())

        def get(self, key):
            return self.rows.get(key)

        def create(self, value=None, expires=None):
            self.rows["created-key"] = {
                "key": "created-key",
                "value": value,
                "expires": expires,
            }
            return "created-key"

        def update(self, key, value, expires):
            self.rows[key] = {"key": key, "value": value, "expires": expires}

        def delete(self, key):
            self.rows.pop(key, None)

    stub = _StubCacheService()
    monkeypatch.setattr(generated_core_views, "svc_cache", lambda: stub)

    create_response = client.post(
        "/api/cache/",
        json={"value": "after-create", "expires": "2099-12-31T23:59:59"},
    )
    assert create_response.status_code == 201
    assert create_response.get_json() == {
        "key": "created-key",
        "value": "after-create",
        "expires": "2099-12-31T23:59:59",
    }

    update_response = client.patch(
        "/api/cache/demo-key",
        json={"value": "after-update", "expires": "2100-01-01T00:00:00"},
    )
    assert update_response.status_code == 200
    assert update_response.get_json() == {
        "key": "demo-key",
        "value": "after-update",
        "expires": "2100-01-01T00:00:00",
    }

    delete_response = client.delete("/api/cache/demo-key")
    assert delete_response.status_code == 200
    assert delete_response.get_json() == {"deleted": True}
