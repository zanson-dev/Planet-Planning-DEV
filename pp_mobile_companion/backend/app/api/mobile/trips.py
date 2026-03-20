from flask import Blueprint, request
from app.schemas.common import TripSchema
from app.services.trips import list_trips, classify_trip

trips_bp = Blueprint('mobile_trips', __name__, url_prefix='/api/mobile/trips')


@trips_bp.get('')
def get_trips():
    return {'data': TripSchema(many=True).dump(list_trips())}


@trips_bp.post('/<int:trip_id>/classify')
def post_classification(trip_id: int):
    payload = request.get_json() or {}
    trip = classify_trip(trip_id, payload['classification'], payload.get('comment'))
    return {'data': TripSchema().dump(trip)}
