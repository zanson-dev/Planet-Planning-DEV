from flask import Blueprint, Response, current_app, render_template, g, request, redirect, url_for, send_file, session
from io import BytesIO, StringIO
import csv
from reportlab.pdfgen import canvas
from utils.auth import login_required
<<<<<<< Updated upstream
from utils.csrf import validate_csrf
from utils.decorators import enforce_permission, require_permission
from utils.request_throttle import consume_request_throttle
=======
from utils.decorators import enforce_permission, require_permission
>>>>>>> Stashed changes
from services.employee_service import EmployeeService


hr_employees_bp = Blueprint("hr_employees", __name__, url_prefix="/hr/employees")


def _check_export_throttle(bucket: str) -> Response | None:
    user = session.get("user") or {}
    actor = str(user.get("username") or user.get("user_id") or "anonymous")
    outcome = consume_request_throttle(
        current_app,
        bucket=bucket,
        actor=actor,
        remote_addr=request.remote_addr,
        max_attempts=int(current_app.config.get("REQUEST_THROTTLE_MAX_ATTEMPTS") or 10),
        window_seconds=int(current_app.config.get("REQUEST_THROTTLE_WINDOW_SECONDS") or 60),
        lockout_seconds=int(current_app.config.get("REQUEST_THROTTLE_LOCKOUT_SECONDS") or 120),
    )
    if outcome["allowed"]:
        return None
    logger = current_app.extensions.get("app_logger")
    if logger:
        uid = user.get("user_id") or user.get("id")
        logger.log_event(
            event_type="security.request_throttled",
            level="warning",
            actor_user_id=int(uid) if uid else None,
            request_id=None,
            route=request.path,
            method=request.method,
            status_code=429,
            duration_ms=None,
            ip=request.remote_addr,
            user_agent=request.headers.get("User-Agent"),
            message="rate_limit_exceeded",
            payload={"bucket": bucket, "retry_after": outcome["retry_after"]},
        )
    return Response("rate limit exceeded", status=429, headers={"Retry-After": str(outcome["retry_after"])})


@hr_employees_bp.route("", methods=["GET", "POST"])
@login_required
def employees_index():
    service = EmployeeService(g.db, actor_user_id=None)
    if request.method == "POST":
        enforce_permission("HR_EMPLOYEE_EDIT")
<<<<<<< Updated upstream
        if not validate_csrf():
            return ("invalid csrf token", 400)
=======
>>>>>>> Stashed changes
        payload = {
            "first_name": (request.form.get("first_name") or "").strip(),
            "last_name": (request.form.get("last_name") or "").strip(),
            "email": (request.form.get("email") or "").strip(),
            "phone": (request.form.get("phone") or "").strip(),
            "department": (request.form.get("department") or "").strip(),
            "title": (request.form.get("title") or "").strip(),
            "status": (request.form.get("status") or "").strip(),
            "hire_date": (request.form.get("hire_date") or "").strip(),
        }
        service.create(payload)
        return redirect(url_for("hr_employees.employees_index"))

    employees = service.list()
    return render_template("hr/employees.html", employees=employees)


@hr_employees_bp.route("/export")
@require_permission("HR_EMPLOYEE_EXPORT")
def employees_export():
    throttled = _check_export_throttle("hr.employees.export")
    if throttled:
        return throttled
    fmt = (request.args.get("format") or "csv").lower()
    employees = EmployeeService(g.db).list()
    if fmt == "pdf":
        buffer = BytesIO()
        pdf = canvas.Canvas(buffer)
        pdf.setFont("Helvetica", 12)
        pdf.drawString(40, 800, "Medarbetare")
        y = 770
        for e in employees:
            pdf.drawString(40, y, f"{e.get('first_name')} {e.get('last_name')} - {e.get('department') or ''}")
            y -= 18
            if y < 40:
                pdf.showPage()
                y = 800
        pdf.save()
        buffer.seek(0)
        return send_file(buffer, mimetype="application/pdf", as_attachment=True, download_name="employees.pdf")

    output = StringIO()
    writer = csv.writer(output)
    writer.writerow(["first_name", "last_name", "email", "department", "title", "status"])
    for e in employees:
        writer.writerow([e.get("first_name"), e.get("last_name"), e.get("email"), e.get("department"), e.get("title"), e.get("status")])
    data = output.getvalue().encode("utf-8")
    buffer = BytesIO(data)
    buffer.seek(0)
    return send_file(buffer, mimetype="text/csv", as_attachment=True, download_name="employees.csv")
