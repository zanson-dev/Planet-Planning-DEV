from flask import jsonify, request


def row_to_dict(row):
    try:
        return dict(row)
    except Exception:
        return row


def payload():
    return request.get_json() or {}


def list_rows(service_factory):
    rows = service_factory().all()
    return jsonify([row_to_dict(row) for row in rows])


def get_row(service_factory, item_id):
    row = service_factory().get(item_id)
    if not row:
        return jsonify({"error": "not found"}), 404
    return jsonify(row_to_dict(row))


def create_row(service_factory, *args):
    new_id = service_factory().create(*args)
    created = service_factory().get(new_id)
    return jsonify(row_to_dict(created)), 201


def update_row(service_factory, item_id, *args):
    service_factory().update(item_id, *args)
    updated = service_factory().get(item_id)
    return jsonify(row_to_dict(updated))


def delete_row(service_factory, item_id):
    service_factory().delete(item_id)
    return jsonify({"deleted": True})
