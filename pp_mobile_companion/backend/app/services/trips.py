from app import db
from app.models.trip import Trip, TripClassification


def list_trips():
    return Trip.query.order_by(Trip.started_at.desc()).all()


def classify_trip(trip_id: int, classification: str, comment: str | None = None):
    trip = Trip.query.get_or_404(trip_id)
    trip.status = classification
    db.session.add(TripClassification(trip_id=trip.id, classification=classification, comment=comment))
    db.session.commit()
    return trip
