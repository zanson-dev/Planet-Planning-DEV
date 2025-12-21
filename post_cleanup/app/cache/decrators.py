from functools import wraps
from cache.cache_engine import cache

def cached(ttl=60):
    """Cache result of function for <ttl> seconds"""

    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            key = f"{fn.__module__}.{fn.__name__}:{args}:{kwargs}"

            cached_value = cache.get(key)
            if cached_value is not None:
                return cached_value

            result = fn(*args, **kwargs)
            cache.set(key, result, ttl)
            return result

        return wrapper

    return decorator