from app import db
from .base import TimestampMixin


class DiaryEntry(db.Model, TimestampMixin):
    __tablename__ = 'diary_entries'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    work_order_id = db.Column(db.Integer, db.ForeignKey('work_orders.id'), nullable=True, index=True)
    title = db.Column(db.String(255), nullable=False)
    body = db.Column(db.Text, nullable=False)
    category = db.Column(db.String(50), nullable=False, default='general')
    gps_lat = db.Column(db.Float, nullable=True)
    gps_lng = db.Column(db.Float, nullable=True)


class PhotoAsset(db.Model, TimestampMixin):
    __tablename__ = 'photo_assets'

    id = db.Column(db.Integer, primary_key=True)
    diary_entry_id = db.Column(db.Integer, db.ForeignKey('diary_entries.id'), nullable=True, index=True)
    work_order_id = db.Column(db.Integer, db.ForeignKey('work_orders.id'), nullable=True, index=True)
    file_path = db.Column(db.String(255), nullable=False)
    caption = db.Column(db.String(255), nullable=True)
    photo_type = db.Column(db.String(50), nullable=False, default='during')
