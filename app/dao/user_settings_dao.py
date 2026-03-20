import json
from datetime import UTC, datetime


class UserSettingsDAO:
    def __init__(self, db):
        self.db = db

    def get(self, user_id: int) -> dict:
        row = self.db.execute(
            "SELECT settings_json FROM user_settings WHERE user_id=?",
            (user_id,),
        ).fetchone()
        if not row:
            return {}
        try:
            raw = row["settings_json"] if isinstance(row, dict) else row[0]
        except Exception:
            raw = row[0]
        try:
            data = json.loads(raw or "{}")
        except Exception:
            data = {}
        return data if isinstance(data, dict) else {}

    def set(self, user_id: int, settings: dict) -> None:
        payload = settings if isinstance(settings, dict) else {}
        raw = json.dumps(payload, ensure_ascii=False)
        ts = datetime.now(UTC).isoformat(sep=" ", timespec="seconds")
        self.db.execute(
            """
            INSERT INTO user_settings (user_id, settings_json, updated_at)
            VALUES (?, ?, ?)
            ON CONFLICT(user_id) DO UPDATE SET
              settings_json=excluded.settings_json,
              updated_at=excluded.updated_at
            """,
            (user_id, raw, ts),
        )
        self.db.commit()
