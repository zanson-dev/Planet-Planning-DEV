# -------------------------------------------------------------
# Logger
# -------------------------------------------------------------
# Simple, thread-safe, color-coded logging for backend systems.
# -------------------------------------------------------------

import threading
from datetime import datetime

_lock = threading.Lock()

# ANSI colors
C_RESET = "\033[0m"
C_RED = "\033[91m"
C_GREEN = "\033[92m"
C_YELLOW = "\033[93m"
C_BLUE = "\033[94m"


def _log(message, prefix="", color=C_RESET):
    with _lock:
        ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        print(f"{color}{prefix}[{ts}] {message}{C_RESET}")


def debug(msg):  _log(msg, "[DEBUG]", C_BLUE)
def info(msg):   _log(msg, "[INFO]", C_GREEN)
def warn(msg):   _log(msg, "[WARN]", C_YELLOW)
def error(msg):  _log(msg, "[ERROR]", C_RED)
