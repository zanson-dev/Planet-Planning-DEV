from __future__ import annotations

from flask import Blueprint, g

from dao.client_management_dao import ClientManagementDAO
from services.crm_manage_mutation_service import CrmManageMutationService
from services.crm_manage_query_service import CrmManageQueryService
manage_clients_bp = Blueprint("manage_clients_page", __name__)


def dao() -> ClientManagementDAO:
    return ClientManagementDAO(g.db)


def _crm_manage_query_service() -> CrmManageQueryService:
    return CrmManageQueryService(dao_factory=dao)


def _crm_manage_mutation_service() -> CrmManageMutationService:
    return CrmManageMutationService(dao_factory=dao)

from views.clients.manage_clients_mutation_routes import (
    client_settings_save,
    contacts_create,
    contacts_delete,
    contacts_update,
    contracts_create,
    contracts_delete,
    contracts_update,
    opportunities_create,
    opportunities_delete,
    opportunities_update,
)
from views.clients.manage_clients_read_routes import (
    client_economy_overview_view,
    client_reports_export_csv,
    client_reports_view,
    client_settings_view,
    contacts_view,
    contracts_view,
)
