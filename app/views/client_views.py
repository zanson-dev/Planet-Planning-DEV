from flask import Blueprint, g, jsonify, request, session

from dao.clientlist_dao import ClientListDAO


client_bp = Blueprint("clients", __name__, url_prefix="/api/clients")


def dao():
    return ClientListDAO(g.db)


@client_bp.route("/", methods=["GET"])
def list_clients():
    if "user" not in session:
        return jsonify({"error": "unauthorized"}), 401
    rows = dao().all()
    return jsonify([dict(r) for r in rows])


@client_bp.route("/<int:client_id>", methods=["GET"])
def get_client(client_id):
    if "user" not in session:
        return jsonify({"error": "unauthorized"}), 401
    row = dao().get(client_id)
    if not row:
        return jsonify({"error": "not found"}), 404
    return jsonify(dict(row))


@client_bp.route("/", methods=["POST"])
def create_client():
    if "user" not in session:
        return jsonify({"error": "unauthorized"}), 401
    data = request.get_json() or {}

    fullname = (data.get("fullname") or "").strip()
    email_address = (data.get("email_address") or "").strip()

    if not fullname:
        return jsonify({"error": "fullname is required"}), 400
    if not email_address:
        return jsonify({"error": "email_address is required"}), 400

    new_id = dao().create(
        fullname=fullname,
        email_address=email_address,
        phone_number=(data.get("phone_number") or None),
        status=(data.get("status") or None),
        client_type=(data.get("client_type") or None),
        company_name=(data.get("company_name") or None),
        company_status=(data.get("company_status") or None),
        area_id=(data.get("area_id") or None),
        contact_name=(data.get("contact_name") or None),
        contact_email=(data.get("contact_email") or None),
        contact_phone=(data.get("contact_phone") or None),
        notes=(data.get("notes") or None),
        create_date=(data.get("create_date") or None),
    )
    created = dao().get(new_id)
    return jsonify(dict(created)), 201

