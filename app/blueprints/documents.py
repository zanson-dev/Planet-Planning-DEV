from flask import Blueprint, render_template, g, request, redirect, url_for
from utils.auth import login_required
from utils.csrf import validate_csrf
from services.document_service import DocumentService


hr_documents_bp = Blueprint("hr_documents", __name__, url_prefix="/hr/documents")


@hr_documents_bp.route("", methods=["GET", "POST"])
@login_required
def documents_index():
    service = DocumentService(g.db, actor_user_id=None)
    if request.method == "POST":
        if not validate_csrf():
            return ("invalid csrf token", 400)
        payload = {
            "employee_id": request.form.get("employee_id"),
            "file_name": request.form.get("file_name"),
            "file_path": request.form.get("file_path"),
            "category": request.form.get("category"),
            "visibility": request.form.get("visibility"),
            "uploaded_by": request.form.get("uploaded_by"),
            "uploaded_at": request.form.get("uploaded_at"),
        }
        service.create(payload)
        return redirect(url_for("hr_documents.documents_index"))

    documents = service.list()
    return render_template("hr/documents.html", documents=documents)
