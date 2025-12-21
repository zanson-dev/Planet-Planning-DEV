from __future__ import annotations

import os
from pathlib import Path

from flask import current_app


def get_invoice_mode() -> str:
    try:
        mode = (current_app.config.get("INVOICE_MODE") or "dev").strip().lower()
    except Exception:
        mode = (os.getenv("INVOICE_MODE") or "dev").strip().lower()
    return mode if mode in {"dev", "prod"} else "dev"


def is_prod() -> bool:
    return get_invoice_mode() == "prod"


def storage_root() -> Path:
    root = None
    try:
        root = current_app.config.get("INVOICE_STORAGE_ROOT")
    except Exception:
        root = None
    root = root or os.getenv("INVOICE_STORAGE_ROOT")
    if root:
        return Path(root)
    return Path(__file__).resolve().parents[1] / "storage"


def ensure_storage_dirs() -> Path:
    root = storage_root()
    (root / "outgoing").mkdir(parents=True, exist_ok=True)
    (root / "incoming").mkdir(parents=True, exist_ok=True)
    (root / "versions" / "outgoing").mkdir(parents=True, exist_ok=True)
    (root / "versions" / "incoming").mkdir(parents=True, exist_ok=True)
    return root


def _safe_child(root: Path, *parts: str) -> Path:
    base = root.resolve()
    p = base.joinpath(*parts).resolve()
    try:
        p.relative_to(base)
    except Exception as exc:
        raise ValueError("Unsafe storage path") from exc
    return p


def outgoing_current_pdf(invoice_id: int) -> Path:
    root = ensure_storage_dirs()
    return _safe_child(root, "outgoing", str(invoice_id), "current.pdf")


def outgoing_version_pdf(invoice_id: int, version: int) -> Path:
    root = ensure_storage_dirs()
    return _safe_child(root, "versions", "outgoing", str(invoice_id), f"v{int(version)}.pdf")


def incoming_current_pdf(incoming_id: int) -> Path:
    root = ensure_storage_dirs()
    return _safe_child(root, "incoming", str(incoming_id), "current.pdf")


def incoming_version_pdf(incoming_id: int, version: int) -> Path:
    root = ensure_storage_dirs()
    return _safe_child(root, "versions", "incoming", str(incoming_id), f"v{int(version)}.pdf")


def relpath_for(path: Path) -> str:
    root = storage_root().resolve()
    p = path.resolve()
    return str(p.relative_to(root)).replace("\\", "/")

