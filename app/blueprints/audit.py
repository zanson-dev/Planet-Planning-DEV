from flask import Blueprint, render_template, g
from utils.decorators import require_permission
from services.audit_service import AuditService


hr_audit_bp = Blueprint("hr_audit", __name__, url_prefix="/hr/audit")


@hr_audit_bp.route("")
@require_permission("HR_AUDIT_VIEW")
def audit_index():
    entries = AuditService(g.db).list()
    return render_template("hr/audit.html", entries=entries)
