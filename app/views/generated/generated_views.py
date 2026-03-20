from flask import jsonify, session
from scaffold.permissions import user_roles
from views.generated.core_views import (
    CORE_GENERATED_BLUEPRINTS,
    svc_cache,
)
from views.generated.domain_views import DOMAIN_GENERATED_BLUEPRINTS
from views.generated.meta_views import (
    META_GENERATED_BLUEPRINTS,
)
GENERATED_BLUEPRINTS = CORE_GENERATED_BLUEPRINTS + META_GENERATED_BLUEPRINTS + DOMAIN_GENERATED_BLUEPRINTS


def _protect_generated_api():
    if not session.get("user"):
        return jsonify({"error": "authentication_required"}), 401
    if "ADMIN" not in user_roles():
        return jsonify({"error": "forbidden"}), 403
    return None


for _bp in GENERATED_BLUEPRINTS:
    _bp.before_request(_protect_generated_api)
