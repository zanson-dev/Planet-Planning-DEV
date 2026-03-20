from flask import Blueprint, request
from app.schemas.common import TimeEntrySchema
from app.services.time_tracking import create_time_entry

time_entries_bp = Blueprint('mobile_time_entries', __name__, url_prefix='/api/mobile/time-entries')


@time_entries_bp.post('')
def create_entry():
    entry = create_time_entry(user_id=1, payload=request.get_json() or {})
    return {
        'data': TimeEntrySchema().dump(entry),
        'meta': {
            'source': 'main_app_mock_gateway',
            'shared_contract': 'mobile_time_entry',
        },
    }, 201
