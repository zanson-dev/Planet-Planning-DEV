import os  # [ADDED]

DB_NAME = "planet_planner.sqlite"
DB_PATH = "/database/"

SECRET_KEY = "1235sE88sdjlle2135569213550"
DEBUG = True

# Server settings
SERVER_GATE = int(os.getenv("SERVER_GATE", "5000"))
SERVER_PATH = os.getenv("SERVER_PATH", "127.0.0.1")

# Application settings
DEBUG = True

# Feature toggles
ENABLE_SOCKET = True
ENABLE_WORKERS = True
ENABLE_CACHE = True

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
