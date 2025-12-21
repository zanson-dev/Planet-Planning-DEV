import time
import threading

class Cache:
    def __init__(self):
        self.store = {}
        self.lock = threading.Lock()

    def set(self, key, value, ttl=None):
        expires = time.time() + ttl if ttl else None

        with self.lock:
            self.store[key] = {
                "value": value,
                "expires": expires
            }

    def get(self, key):
        with self.lock:
            entry = self.store.get(key)
            if not entry:
                return None

            expires = entry["expires"]
            if expires and time.time() > expires:
                # expire entry
                del self.store[key]
                return None

            return entry["value"]

    def delete(self, key):
        with self.lock:
            if key in self.store:
                del self.store[key]

    def clear(self):
        with self.lock:
            self.store = {}


# Global cache instance
cache = Cache()
