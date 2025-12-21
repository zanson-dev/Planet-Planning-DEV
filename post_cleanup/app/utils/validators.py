# -------------------------------------------------------------
# Validators
# -------------------------------------------------------------
# Provides:
#   - validate_username
#   - validate_password
#   - validate_date
#   - validate_task
# -------------------------------------------------------------

import re
from datetime import datetime


def validate_username(username: str) -> bool:
    """
    Username must be:
      - 3 to 30 chars
      - alphanumeric + _ allowed
    """
    return bool(re.match(r"^[A-Za-z0-9_]{3,30}$", username))


def validate_password(password: str) -> bool:
    """
    Password must contain:
      - min 6 chars
      - at least 1 digit
      - at least 1 letter
    """
    if len(password) < 6:
        return False
    if not re.search(r"[A-Za-z]", password):
        return False
    if not re.search(r"[0-9]", password):
        return False
    return True


def validate_date(d: str) -> bool:
    try:
        datetime.strptime(d, "%Y-%m-%d")
        return True
    except:
        return False


def validate_task(name: str, start: str, end: str) -> bool:
    if len(name.strip()) == 0:
        return False
    if not validate_date(start) or not validate_date(end):
        return False
    return True
