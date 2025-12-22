EXEMPT_PREFIXES = (
        "/static/",
        "/auth/",
        "/api/",
        "/socket.io",
        "/config/",
        "/display/",
        # Invoice PDFs must be served directly (iframes/new tabs) and should not be intercepted by the scaffold shell.
        "/invoices/files/",
        "/__health",
    )

def _is_scaffold_exempt_path(path: str) -> bool:
    return path.startswith(EXEMPT_PREFIXES)
