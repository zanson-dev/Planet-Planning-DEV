from flask import Blueprint, request, jsonify, g
from datetime import datetime
from services.task_service import Task_Service

task_bp = Blueprint("task", __name__, url_prefix="/task")

def svc():
    return Task_Service(g.db)

def now():
    return datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")


def validate_dates(start, end):
    if start and end and start > end:
        return False, "start_date must be <= end_date"
    return True, ""


def row_to_dict(row):
    return dict(row) if row is not None else None


@task_bp.route("/", methods=["GET", "POST"])
def gantt_task():
    db = g.db
    if request.method == "GET":
        rows = db.execute("SELECT * FROM gantt_task ORDER BY created_at DESC").fetchall()
        return jsonify([row_to_dict(r) for r in rows])

    data = request.get_json() or {}
    name = (data.get("name") or "").strip()
    if not name:
        return jsonify({"error": "name required"}), 400
    start_date = data.get("start_date")
    end_date = data.get("end_date")
    ok, msg = validate_dates(start_date, end_date)
    if not ok:
        return jsonify({"error": msg}), 400

    db.execute(
        """
        INSERT INTO gantt_task (name, description, status, start_date, end_date, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            name,
            data.get("description"),
            data.get("status", "planned"),
            start_date,
            end_date,
            now(),
            now(),
        ),
    )
    db.commit()
    pid = db.execute("SELECT last_insert_rowid() AS id").fetchone()["id"]
    row = db.execute("SELECT * FROM gantt_task WHERE id=?", (pid,)).fetchone()
    return jsonify(row_to_dict(row)), 201


@task_bp.route("/gantt_task/<int:pid>", methods=["GET", "PUT", "DELETE"])
def project_detail(pid):
    db = g.db
    row = db.execute("SELECT * FROM gantt_task WHERE id=?", (pid,)).fetchone()
    if not row:
        return jsonify({"error": "not found"}), 404

    if request.method == "GET":
        return jsonify(row_to_dict(row))

    if request.method == "DELETE":
        db.execute(
            "UPDATE gantt_task SET status='archived', updated_at=? WHERE id=?", (now(), pid)
        )
        db.commit()
        return jsonify({"status": "archived"})

    data = request.get_json() or {}
    start_date = data.get("start_date", row["start_date"])
    end_date = data.get("end_date", row["end_date"])
    ok, msg = validate_dates(start_date, end_date)
    if not ok:
        return jsonify({"error": msg}), 400

    db.execute(
        """
        UPDATE gantt_task
        SET name=?, description=?, status=?, start_date=?, end_date=?, updated_at=?
        WHERE id=?
        """,
        (
            data.get("name", row["name"]),
            data.get("description", row["description"]),
            data.get("status", row["status"]),
            start_date,
            end_date,
            now(),
            pid,
        ),
    )
    db.commit()
    row = db.execute("SELECT * FROM gantt_task WHERE id=?", (pid,)).fetchone()
    return jsonify(row_to_dict(row))


@task_bp.route("/gantt_task/<int:pid>/tasks", methods=["GET", "POST"])
def project_tasks(pid):
    db = g.db
    project = db.execute("SELECT * FROM gantt_task WHERE id=?", (pid,)).fetchone()
    if not project:
        return jsonify({"error": "project not found"}), 404

    if request.method == "GET":
        rows = db.execute(
            "SELECT * FROM tasks WHERE project_id=? ORDER BY start_date", (pid,)
        ).fetchall()
        return jsonify([row_to_dict(r) for r in rows])

    data = request.get_json() or {}
    name = (data.get("name") or "").strip()
    if not name:
        return jsonify({"error": "name required"}), 400
    start_date = data.get("start_date")
    end_date = data.get("end_date")
    ok, msg = validate_dates(start_date, end_date)
    if not ok:
        return jsonify({"error": msg}), 400

    db.execute(
        """
        INSERT INTO tasks (project_id, name, description, start_date, end_date, progress, assignee, status, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            pid,
            name,
            data.get("description"),
            start_date,
            end_date,
            int(data.get("progress", 0)),
            data.get("assignee"),
            data.get("status", "not_started"),
            now(),
            now(),
        ),
    )
    db.commit()
    tid = db.execute("SELECT last_insert_rowid() AS id").fetchone()["id"]
    row = db.execute("SELECT * FROM tasks WHERE id=?", (tid,)).fetchone()
    return jsonify(row_to_dict(row)), 201


@task_bp.route("/gantt_tasks/<int:tid>", methods=["GET", "PUT", "DELETE"])
def task_detail(tid):
    db = g.db
    row = db.execute("SELECT * FROM gantt_tasks WHERE id=?", (tid,)).fetchone()
    if not row:
        return jsonify({"error": "not found"}), 404

    if request.method == "GET":
        return jsonify(row_to_dict(row))

    if request.method == "DELETE":
        db.execute("DELETE FROM gantt_tasks WHERE id=?", (tid,))
        db.commit()
        return jsonify({"status": "deleted"})

    data = request.get_json() or {}
    start_date = data.get("start_date", row["start_date"])
    end_date = data.get("end_date", row["end_date"])
    ok, msg = validate_dates(start_date, end_date)
    if not ok:
        return jsonify({"error": msg}), 400

    db.execute(
        """
        UPDATE gantt_tasks
        SET name=?, description=?, start_date=?, end_date=?, progress=?, assignee=?, status=?, updated_at=?
        WHERE id=?
        """,
        (
            data.get("name", row["name"]),
            data.get("description", row["description"]),
            start_date,
            end_date,
            int(data.get("progress", row["progress"])),
            data.get("assignee", row["assignee"]),
            data.get("status", row["status"]),
            now(),
            tid,
        ),
    )
    db.commit()
    row = db.execute("SELECT * FROM gantt_tasks WHERE id=?", (tid,)).fetchone()
    return jsonify(row_to_dict(row))


@task_bp.route("/reorder/<int:taskId>", methods=["PUT"])
def sortTaskList():
    data = request.get_json()
    if not data or "sort_orderId" not in data:
            return jsonify({"status":"error", "message":"could not find sort_orderId in request"}), 400
    
    sorting = svc().update_sort_order(data["sort_orderId"])

    if not sorting:
        return jsonify({"status":"error", "message": "Sorting failed!"})
    
    return jsonify({"status":"success", "sorting": sorting})