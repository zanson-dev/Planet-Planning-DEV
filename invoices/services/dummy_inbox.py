from __future__ import annotations

import random
from datetime import UTC, datetime, timedelta
from typing import Any

from invoices.services.pdf_service import render_dummy_incoming_invoice_pdf


def generate_dummy_incoming_meta() -> dict[str, Any]:
    suppliers = [
        ("Nordic Supplies AB", "invoice@nordicsupplies.example"),
        ("Bygg & Fix KB", "faktura@byggfix.example"),
        ("Stadens Elservice", "billing@elservice.example"),
    ]
    supplier_name, supplier_email = random.choice(suppliers)
    amount = round(random.uniform(500, 12500), 2)
    due_date = (datetime.now(UTC).date() + timedelta(days=14)).isoformat()

    # For dev/testing: include a project/account reference that the workflow can auto-detect.
    # Adjust this to an existing project/account mapping in your environment.
    project_account = "5004"
    return {
        "supplier_name": supplier_name,
        "supplier_email": supplier_email,
        "amount": amount,
        "currency": "SEK",
        "due_date": due_date,
        "project_account": project_account,
        "reference": f"Project: {project_account} | Project account: {project_account} | SIM-{random.randint(100000, 999999)}",
    }


def generate_dummy_incoming_pdf() -> tuple[dict[str, Any], bytes, str]:
    meta = generate_dummy_incoming_meta()
    pdf = render_dummy_incoming_invoice_pdf(meta)
    return meta, pdf.content, pdf.sha256
