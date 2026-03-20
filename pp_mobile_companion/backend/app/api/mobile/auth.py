from flask import Blueprint, current_app, request
from flask_jwt_extended import create_access_token
from app.integrations.main_app.auth_adapter import (
    build_mobile_auth_contract,
    resolve_mobile_identity,
)

auth_bp = Blueprint('mobile_auth', __name__, url_prefix='/api/mobile/auth')


@auth_bp.post('/login')
def login():
    payload = request.get_json() or {}
    auth_mode = current_app.config.get('MOBILE_AUTH_MODE', 'demo')
    identity = resolve_mobile_identity(payload, auth_mode=auth_mode)
    token_identity = identity.external_user_id or identity.email
    access_token = create_access_token(
        identity=token_identity,
        additional_claims={
            'email': identity.email,
            'role': identity.role,
            'auth_source': identity.source,
            'auth_mode': auth_mode,
        },
    )
    return {
        'data': build_mobile_auth_contract(
            identity,
            access_token=access_token,
            auth_mode=auth_mode,
        )
    }
