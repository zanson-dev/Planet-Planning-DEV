import os  # [ADDED]


def _env_str(name: str, default: str = "", legacy_names: tuple[str, ...] = ()) -> str:
    for key in (name, *legacy_names):
        value = os.getenv(key)
        if value is not None:
            return value
    return default


def _env_flag(name: str, default: str = "1") -> bool:
    return _env_str(name, default).strip().lower() not in {"0", "false", "off", "no"}


def _env_flag_compat(name: str, default: str = "1", legacy_names: tuple[str, ...] = ()) -> bool:
    return _env_str(name, default, legacy_names=legacy_names).strip().lower() not in {"0", "false", "off", "no"}


def _env_int(name: str, default: str) -> int:
    try:
        return int(_env_str(name, default))
    except (TypeError, ValueError):
        return int(default)

DB_NAME = "planet_planner.sqlite"
DB_PATH = "/database/"

DEBUG = _env_flag_compat("APP_DEBUG", _env_str("IS_DEBUG", "0"), legacy_names=("DEBUG",))
SECRET_KEY = _env_str("SECRET_KEY") or ("dev" if DEBUG else "change-me")
ALLOW_UNSAFE_WERKZEUG = _env_flag("ALLOW_UNSAFE_WERKZEUG", "1" if DEBUG else "0")

# Session / security baseline
SESSION_COOKIE_NAME = _env_str("SESSION_COOKIE_NAME", "planet_planner_session")
SESSION_COOKIE_HTTPONLY = _env_flag("SESSION_COOKIE_HTTPONLY", "1")
SESSION_COOKIE_SECURE = _env_flag("SESSION_COOKIE_SECURE", "0")
SESSION_COOKIE_SAMESITE = _env_str("SESSION_COOKIE_SAMESITE", "Lax") or "Lax"
PERMANENT_SESSION_LIFETIME_MINUTES = _env_int("PERMANENT_SESSION_LIFETIME_MINUTES", "480")
SECURITY_HEADERS_ENABLED = _env_flag("SECURITY_HEADERS_ENABLED", "1")
<<<<<<< Updated upstream
CSP_ENABLED = _env_flag("CSP_ENABLED", "1")
=======
>>>>>>> Stashed changes
CSRF_ENABLED = _env_flag("CSRF_ENABLED", "1")
LOGIN_MAX_ATTEMPTS = _env_int("LOGIN_MAX_ATTEMPTS", "5")
LOGIN_WINDOW_SECONDS = _env_int("LOGIN_WINDOW_SECONDS", "300")
LOGIN_LOCKOUT_SECONDS = _env_int("LOGIN_LOCKOUT_SECONDS", "300")
<<<<<<< Updated upstream
REQUEST_THROTTLE_MAX_ATTEMPTS = _env_int("REQUEST_THROTTLE_MAX_ATTEMPTS", "10")
REQUEST_THROTTLE_WINDOW_SECONDS = _env_int("REQUEST_THROTTLE_WINDOW_SECONDS", "60")
REQUEST_THROTTLE_LOCKOUT_SECONDS = _env_int("REQUEST_THROTTLE_LOCKOUT_SECONDS", "120")
MAX_CONTENT_LENGTH = _env_int("MAX_CONTENT_LENGTH", str(16 * 1024 * 1024))
PROJECT_DIARY_IMAGE_MAX_FILES = _env_int("PROJECT_DIARY_IMAGE_MAX_FILES", "5")
PROJECT_DIARY_IMAGE_MAX_BYTES = _env_int("PROJECT_DIARY_IMAGE_MAX_BYTES", str(5 * 1024 * 1024))
PROJECT_DIARY_IMAGE_ALLOWED_TYPES = _env_str(
    "PROJECT_DIARY_IMAGE_ALLOWED_TYPES",
    "image/jpeg,image/png,image/webp,image/gif",
)
=======
>>>>>>> Stashed changes

# Server settings
SERVER_GATE = _env_int("SERVER_GATE", "5000")
SERVER_PATH = _env_str("SERVER_PATH", "127.0.0.1")

# Feature toggles
ENABLE_SOCKET = _env_flag("ENABLE_SOCKET", "1")
ENABLE_WORKERS = _env_flag("ENABLE_WORKERS", "1")
ENABLE_CACHE = _env_flag("ENABLE_CACHE", "1")
ENABLE_LOGGING_INIT = _env_flag("ENABLE_LOGGING_INIT", "1")
ENABLE_DB_INIT = _env_flag("ENABLE_DB_INIT", "1")
ENABLE_DB_MIGRATIONS = _env_flag("ENABLE_DB_MIGRATIONS", "1")

# Application identity
APP_NAME = "Planner Planet"
APP_VERSION = "0.0.1[E-develop]"

THEME = "darkblue"

# Worker configuration
WORKER_INTERVAL_SECONDS = 60

# Realtime settings
SOCKET_MESSAGE_NAMESPACE = "/events"

#Basedir for database
BASE_DIR = os.path.dirname(os.path.abspath(__file__))          # [ADDED]
DB_PATH = os.path.join(BASE_DIR, "database")                   # [CHANGED]
DB_FILE = os.path.join(DB_PATH, DB_NAME)                       # [ADDED]
