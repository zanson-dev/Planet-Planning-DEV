import time, json

class CacheDAO:
    def __init__(self, db):
        self.db = db

    def get(self, key):
        row = self.db.execute(
            "SELECT value, expires FROM cache WHERE key=?", (key,)
        ).fetchone()

        if not row:
            return None

        value, expires = row

        if expires and time.time() > expires:
            self.delete(key)
            return None

        return json.loads(value)

    def set(self, key, value, ttl=None):
        expires = time.time() + ttl if ttl else None
        self.db.execute(
            "REPLACE INTO cache (key, value, expires) VALUES (?, ?, ?)",
            (key, json.dumps(value), expires)
        )
        self.db.commit()

    def delete(self, key):
        self.db.execute("DELETE FROM cache WHERE key=?", (key,))
        self.db.commit()
