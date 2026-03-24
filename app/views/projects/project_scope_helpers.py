from flask import g

from scaffold.permissions import user_roles
from utils.decorators import log_role_denied, log_scope_denied
from views.projects.project_service_helpers import _user_id, svc


def _ensure_admin_or_manager():
    roles = user_roles()
    if not ({"ADMIN", "MANAGER"} & roles):
        from flask import abort

        log_role_denied(required_roles=["ADMIN", "MANAGER"], gate="projects.admin_or_manager")
        abort(403)


def _ensure_economy_viewer():
    _ensure_admin_or_manager()


def _project_owner_user_id(pid: int) -> int | None:
    try:
        row = g.db.execute("SELECT user_id FROM project WHERE project_id = ?", (int(pid),)).fetchone()
    except Exception:
        return None
    if not row:
        return None
    raw = row["user_id"] if hasattr(row, "keys") and "user_id" in row.keys() else row[0]
    try:
        return int(raw) if raw is not None else None
    except Exception:
        return None


def _project_approver_user_ids(pid: int) -> set[int]:
    try:
        rows = g.db.execute(
            """
            SELECT team_leader_user_id, project_manager_user_id
              FROM project_approver_map
             WHERE project_id = ?
            """,
            (int(pid),),
        ).fetchall()
    except Exception:
        return set()

    ids: set[int] = set()
    for row in rows:
        for key in ("team_leader_user_id", "project_manager_user_id"):
            raw = row[key] if hasattr(row, "keys") and key in row.keys() else None
            try:
                if raw is not None:
                    ids.add(int(raw))
            except Exception:
                continue
    return ids


def _can_access_project(pid: int) -> bool:
    roles = user_roles()
    if {"ADMIN", "MANAGER"} & roles:
        return True

    uid = _user_id()
    if uid is None:
        return False

    owner_user_id = _project_owner_user_id(pid)
    approver_ids = _project_approver_user_ids(pid)

    if owner_user_id is not None and int(owner_user_id) == int(uid):
        return True
    if int(uid) in approver_ids:
        return True

    # Legacy compatibility: if no explicit owner/scope mapping is set, keep read access.
    if owner_user_id is None and not approver_ids:
        return True
    return False


def _ensure_project_scope(pid: int, *, gate: str) -> None:
    if _can_access_project(pid):
        return
    from flask import abort

    log_scope_denied(gate=gate, resource="project", resource_id=int(pid))
    abort(403)


def _project_id_for_task(task_id: int) -> int | None:
    task = svc().get_task(task_id)
    if not task:
        return None
    try:
        return int(task.get("project_id"))
    except Exception:
        return None


def _project_id_for_time_entry(entry_id: int) -> int | None:
    entry = svc().get_time_entry(entry_id)
    if not entry:
        return None
    try:
        return int(entry.get("project_id"))
    except Exception:
        return None


def _project_id_for_diary_entry(diary_id: int) -> int | None:
    entry = svc().get_diary_entry(diary_id)
    if not entry:
        return None
    try:
        return int(entry.get("project_id"))
    except Exception:
        return None


def _project_id_for_diary_image(image_id: int) -> int | None:
    row = svc().project_diary_image_dao.get(image_id)
    if not row:
        return None
    try:
        diary_id = int(row["diary_id"])
    except Exception:
        return None
    return _project_id_for_diary_entry(diary_id)


def _project_id_for_cost_estimate_item(item_id: int) -> int | None:
    try:
        row = g.db.execute(
            """
            SELECT p.project_id
              FROM cost_estimate_item cei
              JOIN project p ON p.cost_estimate_id = cei.cost_estimate_id
             WHERE cei.cost_estimate_item_id = ?
            """,
            (int(item_id),),
        ).fetchone()
    except Exception:
        return None
    if not row:
        return None
    try:
        return int(row["project_id"])
    except Exception:
        try:
            return int(row[0])
        except Exception:
            return None


def _project_id_for_outgoing_invoice(invoice_id: int) -> int | None:
    try:
        row = g.db.execute(
            "SELECT project_id FROM outgoing_invoice WHERE invoice_id = ?",
            (int(invoice_id),),
        ).fetchone()
    except Exception:
        return None
    if not row:
        return None
    try:
        return int(row["project_id"])
    except Exception:
        try:
            return int(row[0])
        except Exception:
            return None
