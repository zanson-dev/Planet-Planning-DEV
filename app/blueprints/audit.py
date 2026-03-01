from flask import Blueprint, render_template, g
from utils.auth import login_required
from services.audit_service import AuditService


hr_audit_bp = Blueprint("hr_audit", __name__, url_prefix="/hr/audit")


@hr_audit_bp.route("")
@login_required
def audit_index():
    entries = AuditService(g.db).list()
    return render_template("hr/audit.html", entries=entries)
