from __future__ import annotations

from typing import Any


def extract_pdf_metadata(pdf_bytes: bytes) -> dict[str, Any]:
    """
    Best-effort PDF metadata extraction.

    Intended for production, but safe to run without optional dependencies:
    if `pypdf` is not available, returns an empty dict.
    """

    try:
        from pypdf import PdfReader  # type: ignore
    except Exception:
        return {}

    try:
        import io

        reader = PdfReader(io.BytesIO(pdf_bytes))
        pages = len(reader.pages)
        text = ""
        for p in reader.pages[:1]:
            try:
                text = (p.extract_text() or "").strip()
            except Exception:
                text = ""
        if len(text) > 600:
            text = text[:600] + "..."
        return {"pages": pages, "text_preview": text}
    except Exception:
        return {}
