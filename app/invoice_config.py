import os


def configure_invoice(app, repo_root):
    # Centralize invoice-related config to keep app.py lean.
    app.config["INVOICE_MODE"] = (os.getenv("INVOICE_MODE") or "dev").strip().lower()
    app.config["INVOICE_STORAGE_ROOT"] = os.getenv("INVOICE_STORAGE_ROOT") or os.path.join(
        repo_root, "invoices", "storage"
    )
    app.config["INVOICE_ENABLE_DEV_SIMULATIONS"] = (
        os.getenv("INVOICE_ENABLE_DEV_SIMULATIONS") or "1"
    ).strip().lower() not in {"0", "false"}
    try:
        app.config["INVOICE_MAX_UPLOAD_BYTES"] = int(
            os.getenv("INVOICE_MAX_UPLOAD_BYTES") or str(20 * 1024 * 1024)
        )
    except Exception:
        app.config["INVOICE_MAX_UPLOAD_BYTES"] = 20 * 1024 * 1024
    app.config["INVOICE_UPLOAD_SCAN_ENABLED"] = (
        os.getenv("INVOICE_UPLOAD_SCAN_ENABLED") or "1"
    ).strip().lower() not in {"0", "false"}
    app.config["INVOICE_UPLOAD_SCAN_BLOCK_PATTERNS"] = (
        os.getenv("INVOICE_UPLOAD_SCAN_BLOCK_PATTERNS") or "EICAR-STANDARD-ANTIVIRUS-TEST-FILE"
    )
