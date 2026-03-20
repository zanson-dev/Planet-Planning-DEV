from app import db
from .base import TimestampMixin


class TimeEntry(db.Model, TimestampMixin):
    __tablename__ = 'time_entries'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    work_order_id = db.Column(db.Integer, db.ForeignKey('work_orders.id'), nullable=True, index=True)
    entry_type = db.Column(db.String(50), nullable=False, default='work')
    started_at = db.Column(db.DateTime, nullable=False)
    ended_at = db.Column(db.DateTime, nullable=True)
    status = db.Column(db.String(50), nullable=False, default='draft')
    comment = db.Column(db.Text, nullable=True)
