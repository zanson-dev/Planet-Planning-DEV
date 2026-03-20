from app import db
from .base import TimestampMixin


class Vehicle(db.Model, TimestampMixin):
    __tablename__ = 'vehicles'

    id = db.Column(db.Integer, primary_key=True)
    reg_number = db.Column(db.String(50), nullable=False, unique=True)
    display_name = db.Column(db.String(255), nullable=False)
    journal_type = db.Column(db.String(50), nullable=False, default='firmabil')


class GpsDevice(db.Model, TimestampMixin):
    __tablename__ = 'gps_devices'

    id = db.Column(db.Integer, primary_key=True)
    provider = db.Column(db.String(50), nullable=False)
    external_id = db.Column(db.String(100), nullable=False, unique=True)
    vehicle_id = db.Column(db.Integer, db.ForeignKey('vehicles.id'), nullable=False, index=True)
