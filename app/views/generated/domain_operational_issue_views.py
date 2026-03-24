from flask import Blueprint, g

from services.generated_services import IssueItemService, IssuesService
from views.generated.common import (
    create_row,
    delete_row,
    get_row,
    list_rows,
    payload,
    update_row,
)


issue_item_bp = Blueprint("issue_item", __name__, url_prefix="/api/issue_item")


def svc_issue_item():
    return IssueItemService(g.db)


@issue_item_bp.route("/", methods=["GET"])
def list_issue_item():
    return list_rows(svc_issue_item)


@issue_item_bp.route("/<int:issue_item_id>", methods=["GET"])
def get_issue_item(issue_item_id):
    return get_row(svc_issue_item, issue_item_id)


@issue_item_bp.route("/", methods=["POST"])
def create_issue_item():
    data = payload()
    return create_row(
        svc_issue_item,
        data.get("issue_id"),
        data.get("item_title"),
        data.get("item_description"),
        data.get("category"),
        data.get("item_status"),
        data.get("assigned_to"),
        data.get("assigned_date"),
        data.get("completed_date"),
        data.get("priority"),
        data.get("estimated_hours"),
        data.get("actual_hours"),
        data.get("created_at"),
        data.get("updated_at"),
        data.get("created_by"),
        data.get("updated_by"),
    )


@issue_item_bp.route("/<int:issue_item_id>", methods=["PUT", "PATCH"])
def update_issue_item(issue_item_id):
    data = payload()
    return update_row(
        svc_issue_item,
        issue_item_id,
        data.get("issue_id"),
        data.get("item_title"),
        data.get("item_description"),
        data.get("category"),
        data.get("item_status"),
        data.get("assigned_to"),
        data.get("assigned_date"),
        data.get("completed_date"),
        data.get("priority"),
        data.get("estimated_hours"),
        data.get("actual_hours"),
        data.get("created_at"),
        data.get("updated_at"),
        data.get("created_by"),
        data.get("updated_by"),
    )


@issue_item_bp.route("/<int:issue_item_id>", methods=["DELETE"])
def delete_issue_item(issue_item_id):
    return delete_row(svc_issue_item, issue_item_id)


issues_bp = Blueprint("issues", __name__, url_prefix="/api/issues")


def svc_issues():
    return IssuesService(g.db)


@issues_bp.route("/", methods=["GET"])
def list_issues():
    return list_rows(svc_issues)


@issues_bp.route("/<int:issue_id>", methods=["GET"])
def get_issues(issue_id):
    return get_row(svc_issues, issue_id)


@issues_bp.route("/", methods=["POST"])
def create_issues():
    data = payload()
    return create_row(
        svc_issues,
        data.get("issue_title"),
        data.get("issue_description"),
        data.get("issue_date"),
        data.get("issue_owner"),
        data.get("issue_status"),
        data.get("issue_calendar"),
    )


@issues_bp.route("/<int:issue_id>", methods=["PUT", "PATCH"])
def update_issues(issue_id):
    data = payload()
    return update_row(
        svc_issues,
        issue_id,
        data.get("issue_title"),
        data.get("issue_description"),
        data.get("issue_date"),
        data.get("issue_owner"),
        data.get("issue_status"),
        data.get("issue_calendar"),
    )


@issues_bp.route("/<int:issue_id>", methods=["DELETE"])
def delete_issues(issue_id):
    return delete_row(svc_issues, issue_id)


OPERATIONAL_ISSUE_BLUEPRINTS = [
    issue_item_bp,
    issues_bp,
]
