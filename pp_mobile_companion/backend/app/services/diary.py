from app import db
from app.models.diary import DiaryEntry


def create_diary_entry(user_id: int, payload: dict) -> DiaryEntry:
    entry = DiaryEntry(
        user_id=user_id,
        work_order_id=payload.get('work_order_id'),
        title=payload['title'],
        body=payload['body'],
        category=payload.get('category', 'general'),
        gps_lat=payload.get('gps_lat'),
        gps_lng=payload.get('gps_lng'),
    )
    db.session.add(entry)
    db.session.commit()
    return entry
