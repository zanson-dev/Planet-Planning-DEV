from datetime import datetime, timedelta
from .base_adapter import BaseGpsAdapter


class MockGpsAdapter(BaseGpsAdapter):
    def fetch_events(self) -> list[dict]:
        now = datetime.utcnow()
        return [
            {
                'external_id': 'mock-1',
                'started_at': (now - timedelta(minutes=45)).isoformat(),
                'ended_at': now.isoformat(),
                'distance_km': 21.7,
                'start_address': 'Uddevalla',
                'end_address': 'Munkedal',
            }
        ]
