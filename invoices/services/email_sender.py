from __future__ import annotations

import os
import smtplib
from email.message import EmailMessage
from pathlib import Path


class EmailSender:
    """
    Production-ready SMTP sender.

    Safety:
      - Must only be used when INVOICE_MODE=prod.
      - SMTP credentials are read from environment variables only.
    """

    def __init__(self, *, invoice_mode: str):
        self.invoice_mode = (invoice_mode or "dev").lower()

    def _assert_prod(self):
        if self.invoice_mode != "prod":
            raise RuntimeError("Email sending is disabled unless INVOICE_MODE=prod")

    def send_pdf(
        self,
        *,
        to_email: str,
        subject: str,
        body: str,
        pdf_path: Path,
        filename: str,
    ):
        self._assert_prod()

        host = os.getenv("INVOICE_SMTP_HOST") or ""
        port = int(os.getenv("INVOICE_SMTP_PORT") or "587")
        username = os.getenv("INVOICE_SMTP_USERNAME") or ""
        password = os.getenv("INVOICE_SMTP_PASSWORD") or ""
        from_email = os.getenv("INVOICE_SMTP_FROM") or username
        use_starttls = (os.getenv("INVOICE_SMTP_STARTTLS") or "1").strip() not in {"0", "false", "False"}

        if not host or not from_email or not username or not password:
            raise RuntimeError("Missing SMTP configuration env vars (INVOICE_SMTP_*)")

        msg = EmailMessage()
        msg["From"] = from_email
        msg["To"] = to_email
        msg["Subject"] = subject
        msg.set_content(body)

        pdf_bytes = pdf_path.read_bytes()
        msg.add_attachment(pdf_bytes, maintype="application", subtype="pdf", filename=filename)

        with smtplib.SMTP(host=host, port=port, timeout=20) as s:
            s.ehlo()
            if use_starttls:
                s.starttls()
                s.ehlo()
            s.login(username, password)
            s.send_message(msg)

