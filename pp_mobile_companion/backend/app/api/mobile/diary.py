from flask import Blueprint, request
from app.schemas.common import DiaryEntrySchema
from app.services.diary import create_diary_entry

diary_bp = Blueprint('mobile_diary', __name__, url_prefix='/api/mobile/diary')


@diary_bp.post('')
def create_entry():
    entry = create_diary_entry(user_id=1, payload=request.get_json() or {})
    return {'data': DiaryEntrySchema().dump(entry)}, 201
