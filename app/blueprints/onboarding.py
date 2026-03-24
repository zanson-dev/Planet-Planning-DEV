from flask import Blueprint, render_template, g, request, redirect, url_for
from utils.auth import login_required
<<<<<<< Updated upstream
from utils.csrf import validate_csrf
=======
>>>>>>> Stashed changes
from utils.decorators import enforce_permission
from services.onboarding_service import OnboardingService


hr_onboarding_bp = Blueprint("hr_onboarding", __name__, url_prefix="/hr/onboarding")


@hr_onboarding_bp.route("", methods=["GET", "POST"])
@login_required
def onboarding_index():
    service = OnboardingService(g.db, actor_user_id=None)
    if request.method == "POST":
        enforce_permission("HR_ONBOARDING_EDIT")
<<<<<<< Updated upstream
        if not validate_csrf():
            return ("invalid csrf token", 400)
=======
>>>>>>> Stashed changes
        payload = {
            "name": request.form.get("name"),
            "description": request.form.get("description"),
        }
        service.create_template(payload)
        return redirect(url_for("hr_onboarding.onboarding_index"))

    templates = service.list_templates()
    return render_template("hr/onboarding.html", templates=templates)
