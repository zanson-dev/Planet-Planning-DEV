from __future__ import annotations


def test_demo_seeded_hr_routes_show_seeded_content(app_instance, demo_seeded, auth_form_post):
    assert demo_seeded["employees"] == 3
    assert demo_seeded["leave_requests"] == 1
    assert demo_seeded["cases"] == 1

    client = app_instance.test_client()
    login = auth_form_post(
        client,
        "/auth/login",
        {"username": "demo_admin", "password": "password123"},
        follow_redirects=False,
    )
    assert login.status_code == 302

    hr_dashboard = client.get("/hr")
    assert hr_dashboard.status_code == 200
    assert "HR-översikt".encode("utf-8") in hr_dashboard.data
    assert "Medarbetare".encode("utf-8") in hr_dashboard.data
    assert "Frånvaroärenden".encode("utf-8") in hr_dashboard.data
    assert "Visa personalöversikten".encode("utf-8") in hr_dashboard.data
    assert "seedad med medarbetare".encode("utf-8") in hr_dashboard.data
    assert b'href="/hr/employees"' in hr_dashboard.data

    hr_employees = client.get("/hr/employees")
    assert hr_employees.status_code == 200
    assert "Medarbetare".encode("utf-8") in hr_employees.data
    assert "Demo Chef".encode("utf-8") in hr_employees.data
    assert "Demo HR".encode("utf-8") in hr_employees.data
    assert "Demo Projekt".encode("utf-8") in hr_employees.data
