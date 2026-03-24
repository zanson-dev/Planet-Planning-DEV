import json
import sqlite3
from datetime import UTC, datetime, timedelta
from pathlib import Path
from dao.project_dao import ProjectDAO
from dao.gantt_task_dao import GanttTaskDAO
from dao.time_entry_dao import TimeEntryDAO
from dao.project_diary_dao import ProjectDiaryDAO
from dao.project_diary_image_dao import ProjectDiaryImageDAO
from dao.user_dao import UserDAO


class ProjectService:

    def __init__(self, db):
        # Ensure rows come back as mappings so serialization works everywhere.
        if hasattr(db, "row_factory") and db.row_factory is None:
            db.row_factory = sqlite3.Row

        self.db = db
        self.project_dao = ProjectDAO(db)
        self.gantt_task_dao = GanttTaskDAO(db)
        self.time_entry_dao = TimeEntryDAO(db)
        self.project_diary_dao = ProjectDiaryDAO(db)
        self.project_diary_image_dao = ProjectDiaryImageDAO(db)
        self.user_dao = UserDAO(db)
    
    def _serialize(self, row):
        if row is None:
            return None

        data = dict(row)

        return {
            "id": data.get("project_id") or data.get("id"),
            "project_id": data.get("project_id") or data.get("id"),
            "name": data.get("project") or data.get("name"),
            "project": data.get("project") or data.get("name"),
            "description": data.get("description") or "",
            "customer_id": data.get("customer_id"),
            "client_id": data.get("client_id"),
            "start_date": data.get("start_date") or data.get("create_date"),
            "end_date": data.get("end_date") or data.get("update_date"),
            "start": data.get("start") or data.get("start_date") or data.get("create_date"),
            "end": data.get("end") or data.get("end_date") or data.get("update_date"),
            "color": data.get("color") or data.get("color_id"),
            "create_date": data.get("create_date"),
            "update_date": data.get("update_date"),
            "budget_id": data.get("budget_id"),
            "cost_estimate_id": data.get("cost_estimate_id"),
            "raw": data,
        }

    def _serialize_task(self, row):
        if row is None:
            return None
        data = dict(row)
        return {
            "id": data.get("task_id"),
            "project_id": data.get("project_id"),
            "name": data.get("name"),
            "start": data.get("start"),
            "end": data.get("end"),
            "progress": float(data.get("progress") or 0),
            "assignee": data.get("assigned_to") or "",
            "dependencies": data.get("dependencies") or "",
            "notes": data.get("notes") or "",
            "color": data.get("color") or "#3b82f6",
            "budget_category_id": data.get("budget_category_id"),
            "sort_order": data.get("sort_order"),
            "is_subheader": bool(data.get("is_subheader") or False),
            "group_id": data.get("group_id"),
            "type": data.get("type") or ("subheader" if data.get("is_subheader") else "task"),
            "raw": data,
        }

    def _serialize_time_entry(self, row):
        if row is None:
            return None
        data = dict(row)
        return {
            "id": data.get("time_entry_id"),
            "project_id": data.get("project_id"),
            "user_id": data.get("user_id"),
            "user_name": data.get("user_name") or data.get("username"),
            "task_id": data.get("task_id"),
            "task_name": data.get("task_name"),
            "entry_date": data.get("entry_date"),
            "hours": float(data.get("hours") or 0),
            "notes": data.get("notes") or "",
            "created_at": data.get("created_at"),
            "updated_at": data.get("updated_at"),
            "project_name": data.get("project_name") or data.get("project"),
            "deviation_id": data.get("deviation_id"),
            "deviation_title": data.get("deviation_title"),
            "raw": data,
        }

    def _serialize_diary_entry(self, row, images=None):
        if row is None:
            return None
        data = dict(row)
        images = images or []
        return {
            "id": data.get("diary_id"),
            "project_id": data.get("project_id"),
            "entry_date": data.get("entry_date"),
            "headline": data.get("headline") or "",
            "progress_notes": data.get("progress_notes") or "",
            "safety_notes": data.get("safety_notes") or "",
            "blockers": data.get("blockers") or "",
            "crew_count": data.get("crew_count"),
            "created_by": data.get("created_by"),
            "user_name": data.get("user_name") or data.get("username"),
            "created_at": data.get("created_at"),
            "raw": data,
            "images": images,
        }

    def _filter_existing_images(self, images):
        existing = []
        for img in images or []:
            try:
                path = img.get("file_path") or img.get("path") or ""
            except AttributeError:
                continue
            rel = path.lstrip("/")
            fs_path = Path(rel)
            if not fs_path.is_absolute():
                fs_path = Path("app") / fs_path
            if fs_path.exists():
                existing.append(img)
        return existing

    def _serialize_image(self, row):
        if not row:
            return None
        data = dict(row)
        if data.get("image_data") in (None, b"", ""):
            return None
        return {
            "id": data.get("image_id"),
            "file_path": data.get("file_path"),
            "content_type": data.get("content_type"),
            "url": f"/project/diary/image/{data.get('image_id')}",
        }

    def _normalize_progress(self, value):
        try:
            val = float(value)
        except (TypeError, ValueError):
            return 0.0
        return max(0.0, min(100.0, val))

    def _normalize_hours(self, value):
        try:
            hours = float(value)
        except (TypeError, ValueError):
            raise ValueError("Hours must be a number")
        if hours < 0:
            raise ValueError("Hours cannot be negative")
        return hours

    def _validate_dates(self, start, end):
        if not start or not end:
            raise ValueError("Start and end dates are required")
        try:
            start_dt = datetime.fromisoformat(str(start))
            end_dt = datetime.fromisoformat(str(end))
        except ValueError:
            raise ValueError("Dates must use YYYY-MM-DD format")
        if start_dt > end_dt:
            raise ValueError("Start date must be before or equal to end date")
        return start_dt, end_dt

    def _validate_entry_date(self, value):
        if not value:
            raise ValueError("Datum kravs")
        try:
            dt = datetime.fromisoformat(str(value)).date()
        except ValueError:
            raise ValueError("Datum maste anges som YYYY-MM-DD")
        return dt.isoformat()
      
    # ---------------------------------------------------------
    # CREATE NEW PROJECT
    # ---------------------------------------------------------
    def create_project(self, data):
        if isinstance(data, str):
            data = json.loads(data or "{}")

        name = (data or {}).get("name")
        description = (data or {}).get("description", "")

        if not name:
            raise ValueError("Project name is required")
        return self.project_dao.create(name, description)

    # ---------------------------------------------------------
    # UPDATE PROJECT
    # ---------------------------------------------------------
    def update_project(self, pid, updated_project):
        if isinstance(updated_project, str):
            updated_project = json.loads(updated_project or "{}")

        payload = updated_project or {}

        name = payload.get("name")
        description = payload.get("description", "")

        if not name:
            raise ValueError("Project name is required")

        update_kwargs = {"name": name, "description": description}

        if "customer_id" in payload:
            customer_id = payload.get("customer_id")
            if customer_id in ("", None):
                customer_id = None
            else:
                try:
                    customer_id = int(customer_id)
                except (TypeError, ValueError):
                    raise ValueError("Customer id must be an integer")
            update_kwargs["customer_id"] = customer_id

        if "client_id" in payload:
            client_id = payload.get("client_id")
            if client_id in ("", None):
                client_id = None
            else:
                try:
                    client_id = int(client_id)
                except (TypeError, ValueError):
                    raise ValueError("Client id must be an integer")
            update_kwargs["client_id"] = client_id

        self.project_dao.update_fields(pid, **update_kwargs)
        return self._serialize(self.project_dao.get(pid))

    # ---------------------------------------------------------
    # DELETE PROJECT (INCLUDING TASKS)
    # ---------------------------------------------------------
    def delete_project(self, pid):
        self.project_dao.delete(pid)
        return True

    # ---------------------------------------------------------
    # GET PROJECT + ALL TASKS
    # ---------------------------------------------------------
    def get_project_with_tasks(self, pid):
        project = self._serialize(self.project_dao.get(pid))

        if not project:
            return None, []

        tasks = self.get_tasks(pid)

        return project, tasks

    # ---------------------------------------------------------
    # GET ALL PROJECTS
    # ---------------------------------------------------------
    def get_all_projects(self):
        return [self._serialize(row) for row in self.project_dao.all()]

    def get_project(self, pid):
        row = self.project_dao.get(pid)
        if not row:
            return None
        return self._serialize(row)

    # ---------------------------------------------------------
    # TASKS (GANTT)
    # ---------------------------------------------------------
    def get_tasks(self, pid):
        return [self._serialize_task(row) for row in self.gantt_task_dao.list_for_project(pid)]

    def get_task(self, task_id):
        return self._serialize_task(self.gantt_task_dao.get(task_id))

    def create_task(self, project_id, payload):
        if isinstance(payload, str):
            payload = json.loads(payload or "{}")

        name = (payload or {}).get("name", "").strip()
        if not name:
            raise ValueError("Task name is required")

        task_type = (payload or {}).get("type") or ("subheader" if (payload or {}).get("is_subheader") else "task")
        start = (payload or {}).get("start") or (payload or {}).get("start_date")
        end = (payload or {}).get("end") or (payload or {}).get("end_date")
        # Category/subheader can omit dates; default to today
        if task_type in ("category", "subheader"):
            if not start:
                start = datetime.utcnow().date().isoformat()
            if not end:
                end = start
        self._validate_dates(start, end)

        progress = self._normalize_progress((payload or {}).get("progress"))
        assigned_to = (payload or {}).get("assignee") or (payload or {}).get("assigned_to")
        is_subheader = bool((payload or {}).get("is_subheader"))
        group_id = (payload or {}).get("group_id")

        # Sort order: use provided if present, otherwise append to end.
        existing = self.gantt_task_dao.list_for_project(project_id)
        next_sort = (max((row["sort_order"] or 0) for row in existing) + 1) if existing else 0
        sort_order = payload.get("sort_order")
        try:
            sort_order = int(sort_order) if sort_order is not None else next_sort
        except (TypeError, ValueError):
            sort_order = next_sort

        # If inserting in the middle, shift existing items down
        if existing and sort_order is not None:
            with self.db:
                self.db.execute(
                    """
                    UPDATE gantt_task
                       SET sort_order = sort_order + 1
                     WHERE project_id = ?
                       AND sort_order IS NOT NULL
                       AND sort_order >= ?
                    """,
                    (project_id, sort_order),
                )

        task_id = self.gantt_task_dao.create(
            project_id,
            name,
            start,
            end,
            progress,
            assigned_to,
            (payload or {}).get("color"),
            (payload or {}).get("dependencies"),
            (payload or {}).get("notes"),
            (payload or {}).get("budget_category_id"),
            sort_order,
            is_subheader,
            group_id,
            task_type,
        )
        return self.get_task(task_id)

    def reorder_tasks(self, project_id, order):
        if not isinstance(order, (list, tuple)):
            raise ValueError("order must be a list")

        # Normalize input IDs to integers
        try:
            new_order_ids = [int(i) for i in order]
        except ValueError:
            raise ValueError("Task IDs must be numeric")

        # Start DB transaction
        cur = self.db.cursor()

        # Fetch existing task IDs for the project
        cur.execute("""
            SELECT task_id
            FROM gantt_task
            WHERE project_id = ?
            ORDER BY sort_order ASC
        """, (project_id,))
        existing_ids = [row["task_id"] for row in cur.fetchall()]

        # Build final order list:
        # 1. Tasks listed by client (in order)
        final_order = []
        for tid in new_order_ids:
            if tid in existing_ids:
                final_order.append(tid)

        # 2. Tasks missing from client list get appended
        for tid in existing_ids:
            if tid not in final_order:
                final_order.append(tid)

        # Update DB order_index for each task
        for index, task_id in enumerate(final_order):
            cur.execute("""
                UPDATE gantt_task
                SET sort_order = ?
                WHERE task_id = ? AND project_id = ?
            """, (index, task_id, project_id))

        self.db.commit()

        return final_order
    
    def update_task(self, task_id, changes):
        if isinstance(changes, str):
            changes = json.loads(changes or "{}")

        existing = self.gantt_task_dao.get(task_id)
        if not existing:
            raise LookupError("Task not found")
        current = dict(existing)

        name = changes.get("name", current.get("name"))
        start = changes.get("start") or changes.get("start_date") or current.get("start")
        end = changes.get("end") or changes.get("end_date") or current.get("end")
        self._validate_dates(start, end)

        progress = self._normalize_progress(changes.get("progress", current.get("progress")))
        assigned_to = changes.get("assignee", changes.get("assigned_to", current.get("assigned_to")))

        self.gantt_task_dao.update(
            task_id,
            changes.get("project_id", current.get("project_id")),
            name,
            start,
            end,
            progress,
            assigned_to,
            changes.get("color", current.get("color")),
            changes.get("dependencies", current.get("dependencies")),
            changes.get("notes", current.get("notes")),
            changes.get("budget_category_id", current.get("budget_category_id")),
            changes.get("sort_order", current.get("sort_order")),
            changes.get("is_subheader", current.get("is_subheader", 0)),
            changes.get("group_id", current.get("group_id")),
            changes.get("type", current.get("type", "task")),
        )
        return self.get_task(task_id)

    def delete_task(self, task_id):
        existing = self.gantt_task_dao.get(task_id)
        if not existing:
            raise LookupError("Task not found")
        self.gantt_task_dao.delete(task_id)
        return True

    # ---------------------------------------------------------
    # TIME REGISTRATION
    # ---------------------------------------------------------
    def get_time_entry(self, entry_id):
        return self._serialize_time_entry(self.time_entry_dao.get(entry_id))

    def get_time_entries(self, project_id):
        return [self._serialize_time_entry(r) for r in self.time_entry_dao.list_for_project(project_id)]
    
    def get_time_entries_all(self):
        return [self._serialize_time_entry(r) for r in self.time_entry_dao.list_all()]

    def create_time_entry(self, project_id, payload, current_user=None):
        if isinstance(payload, str):
            payload = json.loads(payload or "{}")

        entry_date = self._validate_entry_date((payload or {}).get("entry_date") or (payload or {}).get("date"))
        hours = self._normalize_hours((payload or {}).get("hours"))

        user_id = None
        try:
            user_id = (current_user or {}).get("user_id")
        except Exception:
            user_id = None
        try:
            user_id = int(user_id) if user_id not in (None, "") else None
        except (TypeError, ValueError):
            user_id = None
        if user_id is None:
            raise ValueError("Ingen anvandare kopplad. Logga in igen.")

        task_id = (payload or {}).get("task_id")
        try:
            task_id = int(task_id) if task_id not in (None, "") else None
        except (TypeError, ValueError):
            task_id = None

        deviation_id = (payload or {}).get("deviation_id")
        try:
            deviation_id = int(deviation_id) if deviation_id not in (None, "") else None
        except (TypeError, ValueError):
            deviation_id = None

        notes = (payload or {}).get("notes") or ""

        entry_id = self.time_entry_dao.create(
            project_id,
            user_id,
            task_id,
            entry_date,
            hours,
            notes,
            deviation_id,
        )
        return self.get_time_entry(entry_id)

    def update_time_entry(self, entry_id, payload):
        if isinstance(payload, str):
            payload = json.loads(payload or "{}")
        existing = self.time_entry_dao.get(entry_id)
        if not existing:
            raise LookupError("Time entry not found")
        data = dict(existing)
        entry_date = self._validate_entry_date((payload or {}).get("entry_date") or data.get("entry_date"))
        hours = self._normalize_hours((payload or {}).get("hours", data.get("hours")))

        # Preserve original user on update
        user_id = data.get("user_id")
        task_id = (payload or {}).get("task_id", data.get("task_id"))
        try:
            task_id = int(task_id) if task_id not in (None, "") else None
        except (TypeError, ValueError):
            task_id = None

        deviation_id = (payload or {}).get("deviation_id", data.get("deviation_id"))
        try:
            deviation_id = int(deviation_id) if deviation_id not in (None, "") else None
        except (TypeError, ValueError):
            deviation_id = None
        notes = (payload or {}).get("notes", data.get("notes"))

        self.time_entry_dao.update(
            entry_id,
            data.get("project_id"),
            user_id,
            task_id,
            entry_date,
            hours,
            notes,
            deviation_id,
        )
        return self.get_time_entry(entry_id)

    def delete_time_entry(self, entry_id):
        existing = self.time_entry_dao.get(entry_id)
        if not existing:
            raise LookupError("Time entry not found")
        self.time_entry_dao.delete(entry_id)
        return True

    # ---------------------------------------------------------
    # DAILY DIARY
    # ---------------------------------------------------------
    def get_diary_entry(self, diary_id):
        row = self.project_diary_dao.get(diary_id)
        if not row:
            return None
        imgs = [self._serialize_image(img) for img in self.project_diary_image_dao.list_for_diary(diary_id)]
        imgs = [img for img in imgs if img]
        return self._serialize_diary_entry(row, imgs)

    def get_diary_entries(self, project_id):
        entries = []
        for r in self.project_diary_dao.list_for_project(project_id):
            did = r["diary_id"]
            imgs = [self._serialize_image(img) for img in self.project_diary_image_dao.list_for_diary(did)]
            imgs = [img for img in imgs if img]
            entries.append(self._serialize_diary_entry(r, imgs))
        return entries

    def create_diary_entry(self, project_id, payload, current_user=None):
        if isinstance(payload, str):
            payload = json.loads(payload or "{}")

        entry_date = self._validate_entry_date((payload or {}).get("entry_date") or (payload or {}).get("date"))
        crew_count = (payload or {}).get("crew_count")
        try:
            crew_count = int(crew_count) if crew_count not in (None, "") else None
        except (TypeError, ValueError):
            crew_count = None

        created_by = (payload or {}).get("created_by")
        if created_by in ("", None):
            try:
                created_by = (current_user or {}).get("user_id")
            except Exception:
                created_by = None
        try:
            created_by = int(created_by) if created_by not in (None, "") else None
        except (TypeError, ValueError):
            created_by = None

        diary_id = self.project_diary_dao.create(
            project_id,
            entry_date,
            (payload or {}).get("headline"),
            (payload or {}).get("progress_notes"),
            (payload or {}).get("safety_notes"),
            (payload or {}).get("blockers"),
            crew_count,
            created_by,
        )
        return self.get_diary_entry(diary_id)

    def update_diary_entry(self, diary_id, payload):
        if isinstance(payload, str):
            payload = json.loads(payload or "{}")

        existing = self.project_diary_dao.get(diary_id)
        if not existing:
            raise LookupError("Diary entry not found")
        data = dict(existing)

        entry_date = self._validate_entry_date((payload or {}).get("entry_date") or data.get("entry_date"))
        crew_count = (payload or {}).get("crew_count", data.get("crew_count"))
        try:
            crew_count = int(crew_count) if crew_count not in (None, "") else None
        except (TypeError, ValueError):
            crew_count = None

        self.project_diary_dao.update(
            diary_id,
            data.get("project_id"),
            entry_date,
            (payload or {}).get("headline", data.get("headline")),
            (payload or {}).get("progress_notes", data.get("progress_notes")),
            (payload or {}).get("safety_notes", data.get("safety_notes")),
            (payload or {}).get("blockers", data.get("blockers")),
            crew_count,
        )
        return self.get_diary_entry(diary_id)

    def delete_diary_entry(self, diary_id):
        existing = self.project_diary_dao.get(diary_id)
        if not existing:
            raise LookupError("Diary entry not found")
        self.project_diary_dao.delete(diary_id)
        return True

    def get_users(self):
        try:
            users = []
            for u in self.user_dao.all():
                data = dict(u)
                users.append(
                    {
                        "user_id": data.get("user_id"),
                        "username": data.get("username"),
                        "email_address": data.get("email_address"),
                    }
                )
            return users
        except Exception:
            return []

    @staticmethod
    def _matches_image_signature(content: bytes, content_type: str) -> bool:
        kind = str(content_type or "").strip().lower()
        if kind == "image/png":
            return content.startswith(b"\x89PNG\r\n\x1a\n")
        if kind == "image/jpeg":
            return content.startswith(b"\xff\xd8\xff")
        if kind == "image/gif":
            return content.startswith((b"GIF87a", b"GIF89a"))
        if kind == "image/webp":
            return len(content) >= 12 and content.startswith(b"RIFF") and content[8:12] == b"WEBP"
        return False

    def add_diary_images(self, diary_id, files, *, max_files=5, max_bytes=5 * 1024 * 1024, allowed_content_types=None):
        allowed_types = {str(value).strip().lower() for value in (allowed_content_types or []) if str(value).strip()}
        if not allowed_types:
            allowed_types = {"image/jpeg", "image/png", "image/webp", "image/gif"}
        files = list(files or [])
        if not files:
            raise ValueError("No files provided")
        if len(files) > int(max_files):
            raise ValueError(f"Too many files provided (max {int(max_files)})")

        added = []
        for f in files:
            filename = Path(str(getattr(f, "filename", "") or "")).name.strip()
            if not filename:
                raise ValueError("Invalid filename")
            if len(filename) > 255:
                raise ValueError("Filename too long")
            content_type = str(getattr(f, "content_type", "") or "").strip().lower()
            if content_type not in allowed_types:
                raise ValueError("Unsupported image type")
            content = f.read()
            if not content:
                raise ValueError("Empty image upload")
            if len(content) > int(max_bytes):
                raise ValueError("Image exceeds size limit")
            if not self._matches_image_signature(content, content_type):
                raise ValueError("Invalid image signature")
            self.project_diary_image_dao.create(
                diary_id,
                filename,
                content,
                content_type,
            )
            added.append(filename)
        return added

    def delete_diary_image(self, image_id):
        row = self.project_diary_image_dao.get(image_id)
        if not row:
            raise LookupError("Image not found")
        self.project_diary_image_dao.delete(image_id)
        return True

    # ---------------------------------------------------------
    # SYNC: Budget items -> readonly gantt tasks
    # ---------------------------------------------------------
    def sync_budget_tasks(self, project_id):
        project_row = self.project_dao.get(project_id)
        if not project_row:
            return
        project = dict(project_row)

        budget_id = project.get("budget_id")
        if not budget_id:
            return

        base_date_raw = project.get("create_date") or project.get("update_date")
        try:
            base_date = datetime.fromisoformat(str(base_date_raw)).date() if base_date_raw else datetime.utcnow().date()
        except Exception:
            base_date = datetime.utcnow().date()

        rows = self.db.execute(
            """
            SELECT bi.budget_item_id,
                   bi.budget_category_id,
                   COALESCE(bi.line_total, 0) AS total,
                   COALESCE(bi.description, '') AS description,
                   bc.name AS category_name
              FROM budget_item bi
              LEFT JOIN budget_category bc ON bc.category_id = bi.budget_category_id
             WHERE bi.budget_id=?
            ORDER BY bi.budget_item_id
            """,
            (budget_id,),
        ).fetchall()

        items = [r for r in rows if (r["total"] or 0) > 0]
        existing = self.gantt_task_dao.list_for_project(project_id)
        budget_tasks = [t for t in existing if (t["assigned_to"] or "") == "__budget__"]
        existing_by_budget = {}
        for t in budget_tasks:
            dep_key = str(t["dependencies"] or "")
            existing_by_budget[dep_key] = t

        palette = ["#60a5fa", "#34d399", "#fbbf24", "#f87171", "#a78bfa", "#22d3ee", "#f472b6", "#f59e0b"]
        used_keys = set()
        for idx, itm in enumerate(items):
            dep_key = str(itm["budget_item_id"])
            used_keys.add(dep_key)
            start_dt = base_date
            end_dt = base_date + timedelta(days=1)
            color = palette[idx % len(palette)]
            name = itm["category_name"] or (itm["description"] or "Post")

            match = existing_by_budget.get(dep_key)
            if match:
                try:
                    sort_val = match["sort_order"]
                except Exception:
                    sort_val = None
                self.gantt_task_dao.update(
                    match["task_id"],
                    project_id,
                    name,
                    start_dt.isoformat(),
                    end_dt.isoformat(),
                    0,
                    "__budget__",  # sentinel
                    color,
                    dep_key,
                    itm["description"] or "",
                    itm["budget_category_id"],
                    sort_val,
                )
            else:
                self.gantt_task_dao.create(
                    project_id,
                    name,
                    start_dt.isoformat(),
                    end_dt.isoformat(),
                    0,
                    "__budget__",
                    color,
                    dep_key,
                    itm["description"] or "",
                    itm["budget_category_id"],
                    None,
                )

        # Remove stale budget tasks
        for t in budget_tasks:
            dep_key = str(t["dependencies"] or "")
            if dep_key not in used_keys:
                self.gantt_task_dao.delete(t["task_id"])

    # ---------------------------------------------------------
    # ANALYTICS / SUMMARY FOR DASHBOARD
    # ---------------------------------------------------------
    def get_project_summary(self, pid):
        tasks = self.get_tasks(pid)
        total = len(tasks)
        done = sum(1 for t in tasks if t["progress"] == 100)
        in_progress = sum(1 for t in tasks if 0 < t["progress"] < 100)
        not_started = sum(1 for t in tasks if t["progress"] == 0)
        delayed = 0
        today = datetime.now(UTC).date()
        for t in tasks:
            try:
                end = datetime.fromisoformat(str(t["end"])).date()
                if end < today and t["progress"] < 100:
                    delayed += 1
            except Exception:
                continue

        return {
            "total": total,
            "done": done,
            "in_progress": in_progress,
            "not_started": not_started,
            "delayed": delayed,
        }
