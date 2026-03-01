from datetime import datetime


class BaseDAO:
    def __init__(self, db):
        self.db = db

    def _now(self) -> str:
        return datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")
