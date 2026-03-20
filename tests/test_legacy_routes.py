from __future__ import annotations


def _assert_json_result(response, payload):
    if isinstance(response, tuple):
        assert response[1] == 200
        assert response[0] == payload
        return
    assert response.status_code == 200
    assert response.get_json() == payload


def test_legacy_project_details_delegates_to_project_view(app_instance, monkeypatch):
    endpoint = app_instance.view_functions["legacy.legacy_project_root"]

    import views.projects.project_views as project_views

    monkeypatch.setattr(
        project_views,
        "view_project_details",
        lambda pid: ({"project_id": pid, "source": "legacy"}, 200),
    )

    with app_instance.test_request_context("/project/42"):
        response = endpoint(pid=42)

    _assert_json_result(response, {"project_id": 42, "source": "legacy"})


def test_legacy_project_schedule_tasks_delegates_with_post(app_instance, monkeypatch):
    endpoint = app_instance.view_functions["legacy.legacy_project_schedule_tasks"]

    import views.projects.project_views as project_views

    monkeypatch.setattr(
        project_views,
        "project_schedule_tasks",
        lambda pid: ({"project_id": pid, "kind": "schedule_tasks"}, 200),
    )

    with app_instance.test_request_context("/project/7/schedule/tasks", method="POST"):
        response = endpoint(pid=7)

    _assert_json_result(response, {"project_id": 7, "kind": "schedule_tasks"})


def test_legacy_cost_estimate_item_delete_delegates(app_instance, monkeypatch):
    endpoint = app_instance.view_functions["legacy.legacy_cost_estimate_item_delete"]

    import views.projects.project_views as project_views

    monkeypatch.setattr(
        project_views,
        "delete_cost_estimate_item",
        lambda item_id: ({"item_id": item_id, "deleted": True}, 200),
    )

    with app_instance.test_request_context("/cost-estimate/item/9/delete", method="POST"):
        response = endpoint(item_id=9)

    _assert_json_result(response, {"item_id": 9, "deleted": True})
