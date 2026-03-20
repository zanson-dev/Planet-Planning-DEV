from flask import Blueprint, g, jsonify, redirect, render_template, request, url_for

from dao.companies_dao import CompaniesDAO
from services.crm_mutation_service import CrmMutationService
from services.crm_query_service import CrmQueryService
from utils.auth import login_required
from utils.csrf import validate_csrf
from utils.decorators import enforce_permission


companies_bp = Blueprint("companies_page", __name__, url_prefix="/companies")


def dao():
    return CompaniesDAO(g.db)


def _crm_query_service() -> CrmQueryService:
    return CrmQueryService(
        g.db,
        client_dao_factory=lambda: None,  # not used in company routes
        company_dao_factory=dao,
    )


def _crm_mutation_service() -> CrmMutationService:
    return CrmMutationService(
        g.db,
        client_dao_factory=lambda: None,  # not used in company routes
        company_dao_factory=dao,
    )


@companies_bp.route("", methods=["GET"])
@companies_bp.route("/", methods=["GET"])
@login_required
def companies_view():
    bundle = _crm_query_service().get_companies_page_bundle()
    return render_template(
        "views/companies.html",
        companies=bundle["companies"],
        areas=bundle["areas"],
        created=(request.args.get("created") == "1"),
        updated=(request.args.get("updated") == "1"),
        deleted=(request.args.get("deleted") == "1"),
        error=request.args.get("error") or "",
    )


@companies_bp.post("/create")
@login_required
def companies_create():
    enforce_permission("CLIENTS_MANAGE")
    if not validate_csrf():
        return redirect(url_for("companies_page.companies_view", error="invalid csrf token"))
    payload = _crm_mutation_service().create_company_from_form(request.form)
    if payload["status"] != "success":
        return redirect(url_for("companies_page.companies_view", error=payload["message"]))
    return redirect(url_for("companies_page.companies_view", created="1"))


@companies_bp.post("/<int:company_id>/update")
@login_required
def companies_update(company_id: int):
    enforce_permission("CLIENTS_MANAGE")
    if not validate_csrf():
        return redirect(url_for("companies_page.companies_view", error="invalid csrf token"))
    payload = _crm_mutation_service().update_company_from_form(company_id, request.form)
    if payload["status"] != "success":
        return redirect(url_for("companies_page.companies_view", error=payload["message"]))
    return redirect(url_for("companies_page.companies_view", updated="1"))


@companies_bp.post("/<int:company_id>/delete")
@login_required
def companies_delete(company_id: int):
    enforce_permission("CLIENTS_MANAGE")
    if not validate_csrf():
        return redirect(url_for("companies_page.companies_view", error="invalid csrf token"))
    payload = _crm_mutation_service().delete_company(company_id)
    if payload["status"] != "success":
        return redirect(url_for("companies_page.companies_view", error=payload["message"]))
    return redirect(url_for("companies_page.companies_view", deleted="1"))


@companies_bp.post("/<int:company_id>/inline-update")
@login_required
def companies_inline_update(company_id: int):
    enforce_permission("CLIENTS_MANAGE")
    if not validate_csrf():
        return jsonify({"status": "error", "message": "invalid csrf token"}), 400
    payload, status_code = _crm_mutation_service().inline_update_company(company_id, request.get_json(silent=True) or {})
    return jsonify(payload), status_code
