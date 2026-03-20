from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime


@dataclass(frozen=True)
class TimerJob:
    job_key: str
    name: str
    description: str


REGISTERED_JOBS = [
    TimerJob(
        job_key="cleanup_cache",
        name="Cache cleanup",
        description="Removes expired cache entries from the database.",
    ),
    TimerJob(
        job_key="auto_progress_update",
        name="Auto progress update",
        description="Background progress estimation for schedules.",
    ),
    TimerJob(
        job_key="send_task_reminders",
        name="Task reminders",
        description="Sends reminders for tasks that are due soon.",
    ),
    TimerJob(
        job_key="watch_repo_changes",
        name="Repo workflow",
        description="Triggers the repo workflow after descriptive commits.",
    ),
    TimerJob(
        job_key="watch_repo_working_tree",
        name="Repo working tree watcher",
        description="Triggers repo workflow on filesystem changes.",
    ),
]


def _row_to_dict(row):
    try:
        return dict(row)
    except Exception:
        return row


def _parse_days(days_value):
    if not days_value:
        return []
    if isinstance(days_value, (list, tuple)):
        raw = days_value
    else:
        raw = [d.strip() for d in str(days_value).split(",") if d.strip()]
    out = []
    for item in raw:
        try:
            day = int(item)
        except (TypeError, ValueError):
            continue
        if 0 <= day <= 6:
            out.append(day)
    return sorted(set(out))


def _normalize_time(value):
    if not value:
        return None
    if isinstance(value, str):
        value = value.strip()
        if not value:
            return None
        parts = value.split(":")
        if len(parts) < 2:
            return None
        try:
            hour = int(parts[0])
            minute = int(parts[1])
        except ValueError:
            return None
        if 0 <= hour <= 23 and 0 <= minute <= 59:
            return f"{hour:02d}:{minute:02d}"
    return None


def _now_local():
    return datetime.now()


class SystemTimerService:
    def __init__(self, db):
        self.db = db

    def ensure_defaults(self) -> None:
        if self.db is None:
            return
        now = datetime.now(UTC).replace(microsecond=0).isoformat()
        for job in REGISTERED_JOBS:
            self.db.execute(
                """
                INSERT OR IGNORE INTO system_timer
                    (job_key, name, description, is_enabled, window_start, window_end, days, created_at, updated_at)
                VALUES (?, ?, ?, 1, NULL, NULL, NULL, ?, ?)
                """,
                (job.job_key, job.name, job.description, now, now),
            )
            self.db.execute(
                "UPDATE system_timer SET name=?, description=? WHERE job_key=?",
                (job.name, job.description, job.job_key),
            )
        self.db.commit()

    def list_timers(self):
        self.ensure_defaults()
        rows = self.db.execute(
            "SELECT * FROM system_timer ORDER BY lower(name)"
        ).fetchall()
        return [self._decorate(_row_to_dict(r)) for r in rows]

    def get_timer(self, job_key: str):
        row = self.db.execute(
            "SELECT * FROM system_timer WHERE job_key=?",
            (job_key,),
        ).fetchone()
        if not row:
            return None
        return self._decorate(_row_to_dict(row))

    def update_timer(self, job_key: str, payload: dict):
        timer = self.get_timer(job_key)
        if not timer:
            return None

        is_enabled = payload.get("is_enabled")
        if isinstance(is_enabled, bool):
            is_enabled = 1 if is_enabled else 0
        elif isinstance(is_enabled, (int, str)):
            is_enabled = 1 if str(is_enabled).strip().lower() in {"1", "true", "yes", "on"} else 0
        else:
            is_enabled = 1 if timer.get("is_enabled") else 0

        all_day = payload.get("all_day")
        if isinstance(all_day, bool):
            all_day = all_day
        else:
            all_day = str(all_day).strip().lower() in {"1", "true", "yes", "on"}

        window_start = _normalize_time(payload.get("window_start"))
        window_end = _normalize_time(payload.get("window_end"))
        if all_day:
            window_start = None
            window_end = None
        if window_start is None or window_end is None:
            if not all_day:
                window_start = None
                window_end = None

        days = payload.get("days")
        days_list = _parse_days(days)
        days_blob = ",".join(str(d) for d in days_list) if days_list else None

        updated_at = datetime.now(UTC).replace(microsecond=0).isoformat()
        self.db.execute(
            """
            UPDATE system_timer
               SET is_enabled=?,
                   window_start=?,
                   window_end=?,
                   days=?,
                   updated_at=?
             WHERE job_key=?
            """,
            (is_enabled, window_start, window_end, days_blob, updated_at, job_key),
        )
        self.db.commit()
        return self.get_timer(job_key)

    def is_allowed(self, job_key: str, now: datetime | None = None) -> bool:
        if self.db is None:
            return True
        try:
            timer = self.get_timer(job_key)
        except Exception:
            return True
        if not timer:
            return True
        return self._is_allowed(timer, now=now)

    def _decorate(self, timer: dict) -> dict:
        days_list = _parse_days(timer.get("days"))
        out = dict(timer)
        out["days_list"] = days_list
        out["allowed_now"] = self._is_allowed(out)
        return out

    def _is_allowed(self, timer: dict, now: datetime | None = None) -> bool:
        if not timer:
            return True
        if not timer.get("is_enabled"):
            return False
        days_list = timer.get("days_list") or _parse_days(timer.get("days"))
        current = now or _now_local()
        if days_list and current.weekday() not in days_list:
            return False
        start = _normalize_time(timer.get("window_start"))
        end = _normalize_time(timer.get("window_end"))
        if not start or not end:
            return True
        current_minutes = current.hour * 60 + current.minute
        start_minutes = int(start.split(":")[0]) * 60 + int(start.split(":")[1])
        end_minutes = int(end.split(":")[0]) * 60 + int(end.split(":")[1])
        if start_minutes <= end_minutes:
            return start_minutes <= current_minutes <= end_minutes
        return current_minutes >= start_minutes or current_minutes <= end_minutes
