from flask import Blueprint, g, jsonify, redirect, render_template, request, session, url_for

from dao.companies_dao import CompaniesDAO
from dao.clientlist_dao import ClientListDAO
from services.crm_mutation_service import CrmMutationService
from services.crm_query_service import CrmQueryService
from utils.auth import login_required
from utils.csrf import validate_csrf
from utils.decorators import enforce_permission, require_permission


client_bp = Blueprint("clients", __name__, url_prefix="/api/clients")
clients_page_bp = Blueprint("clients_page", __name__, url_prefix="/clients")


def dao():
    return ClientListDAO(g.db)


def companies_dao():
    return CompaniesDAO(g.db)


def _crm_query_service() -> CrmQueryService:
    return CrmQueryService(
        g.db,
        client_dao_factory=dao,
        company_dao_factory=companies_dao,
    )


def _crm_mutation_service() -> CrmMutationService:
    return CrmMutationService(
        g.db,
        client_dao_factory=dao,
        company_dao_factory=companies_dao,
    )


@clients_page_bp.route("", methods=["GET"])
@clients_page_bp.route("/", methods=["GET"])
@login_required
def clients_view():
    bundle = _crm_query_service().get_clients_page_bundle()
    return render_template(
        "views/clients.html",
        clients=bundle["clients"],
        companies=bundle["companies"],
        created=(request.args.get("created") == "1"),
        updated=(request.args.get("updated") == "1"),
        deleted=(request.args.get("deleted") == "1"),
        error=request.args.get("error") or "",
    )


@clients_page_bp.post("/create")
@login_required
def clients_create():
    enforce_permission("CLIENTS_MANAGE")
    if not validate_csrf():
        return redirect(url_for("clients_page.clients_view", error="invalid csrf token"))
    payload = _crm_mutation_service().create_client_from_form(request.form)
    if payload["status"] != "success":
        return redirect(url_for("clients_page.clients_view", error=payload["message"]))
    return redirect(url_for("clients_page.clients_view", created="1"))


@clients_page_bp.post("/<int:client_id>/update")
@login_required
def clients_update(client_id: int):
    enforce_permission("CLIENTS_MANAGE")
    if not validate_csrf():
        return redirect(url_for("clients_page.clients_view", error="invalid csrf token"))
    payload = _crm_mutation_service().update_client_from_form(client_id, request.form)
    if payload["status"] != "success":
        return redirect(url_for("clients_page.clients_view", error=payload["message"]))
    return redirect(url_for("clients_page.clients_view", updated="1"))


@clients_page_bp.post("/<int:client_id>/delete")
@login_required
def clients_delete(client_id: int):
    enforce_permission("CLIENTS_MANAGE")
    if not validate_csrf():
        return redirect(url_for("clients_page.clients_view", error="invalid csrf token"))
    payload = _crm_mutation_service().delete_client(client_id)
    if payload["status"] != "success":
        return redirect(url_for("clients_page.clients_view", error=payload["message"]))
    return redirect(url_for("clients_page.clients_view", deleted="1"))


@clients_page_bp.post("/<int:client_id>/inline-update")
@login_required
def clients_inline_update(client_id: int):
    enforce_permission("CLIENTS_MANAGE")
    if not validate_csrf():
        return jsonify({"status": "error", "message": "invalid csrf token"}), 400
    payload, status_code = _crm_mutation_service().inline_update_client(client_id, request.get_json(silent=True) or {})
    return jsonify(payload), status_code


@client_bp.route("/", methods=["GET"])
def list_clients():
    if "user" not in session:
        return jsonify({"error": "unauthorized"}), 401
    return jsonify(_crm_query_service().list_clients_api())


@client_bp.route("/<int:client_id>", methods=["GET"])
def get_client(client_id):
    if "user" not in session:
        return jsonify({"error": "unauthorized"}), 401
    row = _crm_query_service().get_client_api(client_id)
    if not row:
        return jsonify({"error": "not found"}), 404
    return jsonify(row)


@client_bp.route("/", methods=["POST"])
@require_permission("CLIENTS_MANAGE")
def create_client():
<<<<<<< Updated upstream
    if not validate_csrf():
        return jsonify({"status": "error", "message": "invalid csrf token"}), 400
=======
>>>>>>> Stashed changes
    payload, status_code = _crm_mutation_service().create_client_from_json(request.get_json() or {})
    return jsonify(payload), status_code
