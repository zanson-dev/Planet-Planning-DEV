from __future__ import annotations

import hashlib
from dataclasses import dataclass
from datetime import UTC, datetime
from io import BytesIO
from pathlib import Path
from typing import Any, Iterable

def _require_reportlab():
    try:
        from reportlab.lib.pagesizes import A4  # type: ignore
        from reportlab.lib.units import mm  # type: ignore
        from reportlab.pdfgen import canvas  # type: ignore
    except Exception as exc:
        raise RuntimeError(
            "PDF generation requires 'reportlab'. Install dependencies from app/requirements.txt."
        ) from exc
    return A4, mm, canvas


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _atomic_write(path: Path, data: bytes):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_bytes(data)
    tmp.replace(path)


@dataclass(frozen=True)
class RenderedPdf:
    content: bytes
    sha256: str


def render_outgoing_invoice_pdf(invoice: dict[str, Any], lines: Iterable[dict[str, Any]]) -> RenderedPdf:
    A4, mm, canvas = _require_reportlab()
    buf = BytesIO()
    c = canvas.Canvas(buf, pagesize=A4)
    width, height = A4

    margin = 18 * mm
    y = height - margin

    c.setFont("Helvetica-Bold", 16)
    c.drawString(margin, y, "Invoice")
    y -= 8 * mm

    c.setFont("Helvetica", 10)
    c.drawString(margin, y, f"Invoice No: {invoice.get('invoice_number') or '-'}")
    y -= 5 * mm
    c.drawString(margin, y, f"Status: {str(invoice.get('status') or '').upper()}")
    y -= 5 * mm

    c.drawString(margin, y, f"Issue date: {invoice.get('issue_date') or '-'}")
    y -= 5 * mm
    c.drawString(margin, y, f"Due date: {invoice.get('due_date') or '-'}")
    y -= 8 * mm

    c.setFont("Helvetica-Bold", 11)
    c.drawString(margin, y, "Bill To")
    y -= 6 * mm
    c.setFont("Helvetica", 10)
    c.drawString(margin, y, (invoice.get("customer_name") or "-")[:90])
    y -= 5 * mm
    if invoice.get("customer_email"):
        c.drawString(margin, y, (invoice.get("customer_email") or "")[:90])
        y -= 5 * mm
    if invoice.get("customer_address"):
        addr = str(invoice.get("customer_address") or "").splitlines()
        for line in addr[:4]:
            c.drawString(margin, y, line[:90])
            y -= 5 * mm
    y -= 4 * mm

    c.setFont("Helvetica-Bold", 10)
    c.drawString(margin, y, "Description")
    c.drawRightString(width - margin - 60 * mm, y, "Qty")
    c.drawRightString(width - margin - 30 * mm, y, "Unit")
    c.drawRightString(width - margin, y, "Amount")
    y -= 4 * mm
    c.line(margin, y, width - margin, y)
    y -= 6 * mm

    c.setFont("Helvetica", 10)
    currency = invoice.get("currency") or ""

    for ln in lines:
        desc = str(ln.get("description") or "").strip() or "-"
        qty = float(ln.get("quantity") or 0)
        unit = str(ln.get("unit") or "").strip()
        unit_price = float(ln.get("unit_price") or 0)
        amount = qty * unit_price

        if y < margin + 35 * mm:
            c.showPage()
            y = height - margin
            c.setFont("Helvetica", 10)

        c.drawString(margin, y, desc[:80])
        c.drawRightString(width - margin - 60 * mm, y, f"{qty:g}")
        c.drawRightString(width - margin - 30 * mm, y, unit[:8])
        c.drawRightString(width - margin, y, f"{amount:,.2f} {currency}".replace(",", " "))
        y -= 6 * mm

    y -= 4 * mm
    c.line(margin, y, width - margin, y)
    y -= 10 * mm

    c.setFont("Helvetica-Bold", 11)
    c.drawRightString(
        width - margin,
        y,
        f"Total: {float(invoice.get('total_gross') or 0):,.2f} {currency}".replace(",", " "),
    )
    y -= 6 * mm
    c.setFont("Helvetica", 9)
    c.drawRightString(width - margin, y, f"Generated: {datetime.now(UTC).replace(microsecond=0).isoformat()}Z")

    c.showPage()
    c.save()
    data = buf.getvalue()
    return RenderedPdf(content=data, sha256=_sha256(data))


def render_dummy_incoming_invoice_pdf(meta: dict[str, Any]) -> RenderedPdf:
    A4, mm, canvas = _require_reportlab()
    buf = BytesIO()
    c = canvas.Canvas(buf, pagesize=A4)
    width, height = A4

    margin = 18 * mm
    y = height - margin

    c.setFont("Helvetica-Bold", 16)
    c.drawString(margin, y, "Supplier Invoice (Simulated)")
    y -= 10 * mm

    c.setFont("Helvetica", 10)
    for k in ["supplier_name", "supplier_email", "amount", "currency", "due_date", "project_account", "reference"]:
        v = meta.get(k)
        if v is None or v == "":
            continue
        c.drawString(margin, y, f"{k.replace('_',' ').title()}: {v}")
        y -= 6 * mm

    c.showPage()
    c.save()
    data = buf.getvalue()
    return RenderedPdf(content=data, sha256=_sha256(data))


def write_pdf(path: Path, pdf: RenderedPdf):
    _atomic_write(path, pdf.content)
