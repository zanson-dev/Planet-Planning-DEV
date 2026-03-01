from datetime import datetime


def now_iso():
    return datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")
