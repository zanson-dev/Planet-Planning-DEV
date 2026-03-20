from app import db
from .base import TimestampMixin


class Trip(db.Model, TimestampMixin):
    __tablename__ = 'trips'

    id = db.Column(db.Integer, primary_key=True)
    vehicle_id = db.Column(db.Integer, db.ForeignKey('vehicles.id'), nullable=False, index=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True, index=True)
    started_at = db.Column(db.DateTime, nullable=False)
    ended_at = db.Column(db.DateTime, nullable=True)
    start_address = db.Column(db.String(255), nullable=True)
    end_address = db.Column(db.String(255), nullable=True)
    distance_km = db.Column(db.Float, nullable=False, default=0)
    status = db.Column(db.String(50), nullable=False, default='unclassified')
    purpose = db.Column(db.String(255), nullable=True)


class TripClassification(db.Model, TimestampMixin):
    __tablename__ = 'trip_classifications'

    id = db.Column(db.Integer, primary_key=True)
    trip_id = db.Column(db.Integer, db.ForeignKey('trips.id'), nullable=False, index=True)
    classification = db.Column(db.String(50), nullable=False)
    comment = db.Column(db.String(255), nullable=True)
