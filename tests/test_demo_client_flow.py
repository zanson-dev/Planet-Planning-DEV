from __future__ import annotations


def test_demo_seeded_client_and_company_routes_show_seeded_content(app_instance, demo_seeded, auth_form_post):
    assert demo_seeded["companies"] == 2
    assert demo_seeded["clients"] == 2

    client = app_instance.test_client()
    login = auth_form_post(
        client,
        "/auth/login",
        {"username": "demo_admin", "password": "password123"},
        follow_redirects=False,
    )
    assert login.status_code == 302

    clients_page = client.get("/clients")
    assert clients_page.status_code == 200
    assert "Klienter".encode("utf-8") in clients_page.data
    assert "DEMO Klient Anna Andersson".encode("utf-8") in clients_page.data
    assert "DEMO Klient Erik Berg".encode("utf-8") in clients_page.data
    assert "DEMO Bygg Nord AB".encode("utf-8") in clients_page.data
    assert "Visa kundrelationerna".encode("utf-8") in clients_page.data
    assert "företagskopplingar".encode("utf-8") in clients_page.data

    companies_page = client.get("/companies")
    assert companies_page.status_code == 200
    assert "Företag".encode("utf-8") in companies_page.data
    assert "DEMO Bygg Nord AB".encode("utf-8") in companies_page.data
    assert "DEMO Fastighet Syd AB".encode("utf-8") in companies_page.data
    assert "Visa bolagsstrukturen".encode("utf-8") in companies_page.data
    assert "seedade bolagen".encode("utf-8") in companies_page.data
