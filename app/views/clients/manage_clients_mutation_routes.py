from __future__ import annotations

from flask import redirect, request, url_for

from utils.auth import login_required
from utils.csrf import validate_csrf
from utils.decorators import enforce_permission
from views.clients import manage_clients_views as base


@base.manage_clients_bp.post("/contracts/create")
@login_required
def contracts_create():
    enforce_permission("CLIENTS_MANAGE")
    if not validate_csrf():
        return redirect(url_for("manage_clients_page.contracts_view", error="invalid csrf token"))
    payload = base._crm_manage_mutation_service().create_contract(request.form)
    if payload["status"] != "success":
        return redirect(url_for("manage_clients_page.contracts_view", error=payload["message"]))
    return redirect(url_for("manage_clients_page.contracts_view", created="1"))


@base.manage_clients_bp.post("/contracts/<int:contract_id>/update")
@login_required
def contracts_update(contract_id: int):
    enforce_permission("CLIENTS_MANAGE")
    if not validate_csrf():
        return redirect(url_for("manage_clients_page.contracts_view", error="invalid csrf token"))
    payload = base._crm_manage_mutation_service().update_contract(contract_id, request.form)
    if payload["status"] != "success":
        return redirect(url_for("manage_clients_page.contracts_view", error=payload["message"]))
    return redirect(url_for("manage_clients_page.contracts_view", updated="1"))


@base.manage_clients_bp.post("/contracts/<int:contract_id>/delete")
@login_required
def contracts_delete(contract_id: int):
    enforce_permission("CLIENTS_MANAGE")
    if not validate_csrf():
        return redirect(url_for("manage_clients_page.contracts_view", error="invalid csrf token"))
    base._crm_manage_mutation_service().delete_contract(contract_id)
    return redirect(url_for("manage_clients_page.contracts_view", deleted="1"))


@base.manage_clients_bp.post("/contacts/create")
@login_required
def contacts_create():
    enforce_permission("CLIENTS_MANAGE")
    if not validate_csrf():
        return redirect(url_for("manage_clients_page.contacts_view", error="invalid csrf token"))
    payload = base._crm_manage_mutation_service().create_contact(request.form)
    if payload["status"] != "success":
        return redirect(url_for("manage_clients_page.contacts_view", error=payload["message"]))
    return redirect(url_for("manage_clients_page.contacts_view", created="1"))


@base.manage_clients_bp.post("/contacts/<int:contact_id>/update")
@login_required
def contacts_update(contact_id: int):
    enforce_permission("CLIENTS_MANAGE")
    if not validate_csrf():
        return redirect(url_for("manage_clients_page.contacts_view", error="invalid csrf token"))
    payload = base._crm_manage_mutation_service().update_contact(contact_id, request.form)
    if payload["status"] != "success":
        return redirect(url_for("manage_clients_page.contacts_view", error=payload["message"]))
    return redirect(url_for("manage_clients_page.contacts_view", updated="1"))


@base.manage_clients_bp.post("/contacts/<int:contact_id>/delete")
@login_required
def contacts_delete(contact_id: int):
    enforce_permission("CLIENTS_MANAGE")
    if not validate_csrf():
        return redirect(url_for("manage_clients_page.contacts_view", error="invalid csrf token"))
    base._crm_manage_mutation_service().delete_contact(contact_id)
    return redirect(url_for("manage_clients_page.contacts_view", deleted="1"))


@base.manage_clients_bp.post("/clients/reports/opportunities/create")
@login_required
def opportunities_create():
    enforce_permission("CLIENTS_MANAGE")
    if not validate_csrf():
        return redirect(url_for("manage_clients_page.client_reports_view", error="invalid csrf token"))
    payload = base._crm_manage_mutation_service().create_opportunity(request.form)
    if payload["status"] != "success":
        return redirect(url_for("manage_clients_page.client_reports_view", error=payload["message"]))
    return redirect(url_for("manage_clients_page.client_reports_view", created="1"))


@base.manage_clients_bp.post("/clients/reports/opportunities/<int:opportunity_id>/update")
@login_required
def opportunities_update(opportunity_id: int):
    enforce_permission("CLIENTS_MANAGE")
    if not validate_csrf():
        return redirect(url_for("manage_clients_page.client_reports_view", error="invalid csrf token"))
    payload = base._crm_manage_mutation_service().update_opportunity(opportunity_id, request.form)
    if payload["status"] != "success":
        return redirect(url_for("manage_clients_page.client_reports_view", error=payload["message"]))
    return redirect(url_for("manage_clients_page.client_reports_view", updated="1"))


@base.manage_clients_bp.post("/clients/reports/opportunities/<int:opportunity_id>/delete")
@login_required
def opportunities_delete(opportunity_id: int):
    enforce_permission("CLIENTS_MANAGE")
    if not validate_csrf():
        return redirect(url_for("manage_clients_page.client_reports_view", error="invalid csrf token"))
    base._crm_manage_mutation_service().delete_opportunity(opportunity_id)
    return redirect(url_for("manage_clients_page.client_reports_view", deleted="1"))


@base.manage_clients_bp.post("/clients/settings/save")
@login_required
def client_settings_save():
    enforce_permission("CLIENT_SETTINGS_EDIT")
    if not validate_csrf():
        return redirect(url_for("manage_clients_page.client_settings_view", error="invalid csrf token"))
    base._crm_manage_mutation_service().save_client_settings(request.form)
    return redirect(url_for("manage_clients_page.client_settings_view", saved="1"))
