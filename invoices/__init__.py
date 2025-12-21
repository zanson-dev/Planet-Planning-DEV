from __future__ import annotations


def get_blueprints():
    from invoices.views.assets_views import invoice_assets_bp
    from invoices.views.files_views import invoice_files_bp
    from invoices.views.incoming_views import incoming_invoices_bp
    from invoices.views.outgoing_views import outgoing_invoices_bp

    return [
        invoice_assets_bp,
        outgoing_invoices_bp,
        incoming_invoices_bp,
        invoice_files_bp,
    ]
