import os
from pathlib import Path


def ensure_dir(path):
    Path(path).mkdir(parents=True, exist_ok=True)
    return path


def safe_filename(name: str) -> str:
    keep = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_ ."
    return "".join(c for c in name if c in keep).strip() or "file"


def build_upload_path(base_dir, filename):
    ensure_dir(base_dir)
    safe = safe_filename(filename)
    return os.path.join(base_dir, safe)
