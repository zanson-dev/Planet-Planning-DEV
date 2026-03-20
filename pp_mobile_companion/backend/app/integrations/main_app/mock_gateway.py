from __future__ import annotations


def list_mobile_work_orders_for_user(*, external_user_id: str | None = None) -> list[dict]:
    # Temporary bridge until the companion reads shared data from the main app.
    # The important part is that the mobile API already exposes a stable contract
    # shape instead of leaking its internal SQLAlchemy model directly.
    _ = external_user_id
    return [
        {
            "id": 101,
            "title": "Service - Brandlarm",
            "project_name": "Planet Planner Demo Projekt 1",
            "customer_name": "DEMO Client Alpha",
            "address": "Uddevalla",
            "status": "in_progress",
            "priority": "high",
            "description": "Fältservice med uppföljning i mobilflödet.",
            "external_project_id": "demo-project-1",
        },
        {
            "id": 102,
            "title": "Sprinklerkontroll",
            "project_name": "Planet Planner Demo Projekt 2",
            "customer_name": "DEMO Client Beta",
            "address": "Munkedal",
            "status": "not_started",
            "priority": "normal",
            "description": "Förberedd arbetsorder för kommande demoflöde.",
            "external_project_id": "demo-project-2",
        },
    ]


def create_mobile_time_entry_for_user(
    *,
    external_user_id: str | None = None,
    payload: dict,
) -> dict:
    _ = external_user_id
    started_at = str(payload["started_at"]).strip()
    ended_at = str(payload.get("ended_at") or "").strip() or None
    work_order_id = payload.get("work_order_id")
    work_order_id = int(work_order_id) if work_order_id not in (None, "") else 101

    work_order_title = "Service - Brandlarm" if work_order_id == 101 else "Sprinklerkontroll"
    external_project_id = "demo-project-1" if work_order_id == 101 else "demo-project-2"

    return {
        "id": 7001,
        "user_id": 1,
        "work_order_id": work_order_id,
        "entry_type": str(payload.get("entry_type") or "work").strip() or "work",
        "started_at": started_at,
        "ended_at": ended_at,
        "status": str(payload.get("status") or "draft").strip() or "draft",
        "comment": str(payload.get("comment") or "").strip() or None,
        "external_project_id": external_project_id,
        "work_order_title": work_order_title,
    }
