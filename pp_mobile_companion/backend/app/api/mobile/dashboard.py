from flask import Blueprint

dashboard_bp = Blueprint('mobile_dashboard', __name__, url_prefix='/api/mobile')


@dashboard_bp.get('/dashboard')
def dashboard():
    return {
        'data': {
            'quick_actions': ['start_day', 'new_time_entry', 'new_diary', 'open_trips'],
            'pending_sync_count': 0,
            'unclassified_trips_count': 2,
        }
    }
