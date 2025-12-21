from __future__ import annotations

from pathlib import Path

from flask import Blueprint


invoice_assets_bp = Blueprint(
    "invoice_assets",
    __name__,
    static_folder=str(Path(__file__).resolve().parents[1] / "static" / "invoices"),
    static_url_path="/static/invoices",
)

