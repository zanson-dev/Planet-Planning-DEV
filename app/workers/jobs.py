import os
import re
import subprocess
from datetime import datetime, timedelta
from pathlib import Path

from context_engine import get_context
from database.dao.cache_dao import CacheDAO
from realtime.socket import socketio


def should_run_job(job_key: str) -> bool:
    db = get_context("db")
    if db is None:
        return True
    try:
        from services.system_timer_service import SystemTimerService

        return SystemTimerService(db).is_allowed(job_key)
    except Exception:
        return True


# -------------------------------------------------------------
#  CLEAN CACHE ENTRIES
# -------------------------------------------------------------
def cleanup_cache():
    """Remove expired rows from the DB-backed cache."""
    db = get_context("db")
    db.execute("DELETE FROM cache WHERE expires IS NOT NULL AND expires < strftime('%s','now')")
    db.commit()
    print("[Worker] Cache cleanup completed.")


# -------------------------------------------------------------
#  AUTO-PROGRESS UPDATE (Optional AI-like estimation)
# -------------------------------------------------------------
def auto_progress_update():
    """
    Example logic:
      - If today's date is between start/end,
        auto-increase progress slightly.
    """
    db = get_context("db")
    # Gantt tasks removed; no-op


# -------------------------------------------------------------
#  SEND TASK REMINDERS
# -------------------------------------------------------------
def send_task_reminders():
    """
    Example:
      - Send reminders for tasks ending "today".
      - Hook into email, Slack, push-notifications later.
    """
    db = get_context("db")
    # Gantt tasks removed; no-op


# -------------------------------------------------------------
#  REPO WATCHER WORKFLOW
# -------------------------------------------------------------
_BAD_COMMIT_MESSAGES = {"asdf", "test", "tmp", "wip"}


def _repo_root() -> Path:
    return Path(__file__).resolve().parents[2]


def _git_output(args: list[str]) -> str | None:
    try:
        result = subprocess.run(
            args,
            cwd=str(_repo_root()),
            capture_output=True,
            text=True,
            check=True,
        )
    except Exception:
        return None
    return (result.stdout or "").strip()


def _last_commit_hash() -> str | None:
    return _git_output(["git", "rev-parse", "HEAD"])


def _commit_message() -> str | None:
    return _git_output(["git", "log", "-1", "--pretty=%B"])


def _is_descriptive_message(message: str | None) -> bool:
    if not message:
        return False
    normalized = " ".join(message.strip().split())
    if not normalized:
        return False
    if normalized.lower() in _BAD_COMMIT_MESSAGES:
        return False
    min_chars = int(os.getenv("REPO_WORKFLOW_MIN_CHARS", "18"))
    min_words = int(os.getenv("REPO_WORKFLOW_MIN_WORDS", "3"))
    words = [w for w in re.split(r"\s+", normalized) if w]
    if len(normalized) < min_chars:
        return False
    if len(words) < min_words:
        return False
    if re.fullmatch(r"[a-zA-Z]{1,4}", normalized):
        return False
    return True


def watch_repo_changes():
    """Trigger the repo workflow when a descriptive commit lands."""
    if os.getenv("REPO_WORKFLOW_ENABLED", "1") != "1":
        return
    repo_root = _repo_root()
    if not (repo_root / ".git").exists():
        return
    db = get_context("db")
    if db is None:
        return

    cache = CacheDAO(db)
    current_hash = _last_commit_hash()
    if not current_hash:
        return
    last_hash = cache.get("repo_workflow.last_commit")
    if current_hash == last_hash:
        return

    cache.set("repo_workflow.last_commit", current_hash)
    message = _commit_message()
    if not _is_descriptive_message(message):
        return

    event = {
        "commit": current_hash,
        "message": message.strip(),
        "source": "commit",
        "timestamp": datetime.utcnow().replace(microsecond=0).isoformat(),
    }
    ttl_seconds = int(os.getenv("REPO_WORKFLOW_TTL_SECONDS", "7200"))
    cache.set("repo_workflow.last_event", event, ttl=ttl_seconds)
    print(f"[Worker] Repo workflow triggered: {event['message']}")


def _working_tree_changes() -> list[str]:
    output = _git_output(["git", "status", "--porcelain"])
    if output is None:
        return []
    paths: list[str] = []
    for line in output.splitlines():
        if len(line) < 4:
            continue
        path = line[3:].strip()
        if not path:
            continue
        paths.append(path)
    return paths[:200]


def watch_repo_working_tree():
    """Trigger the repo workflow on working tree changes (filesystem watcher)."""
    if os.getenv("REPO_FS_WATCH_ENABLED", "1") != "1":
        return
    repo_root = _repo_root()
    if not (repo_root / ".git").exists():
        return
    db = get_context("db")
    if db is None:
        return

    cache = CacheDAO(db)
    changes = _working_tree_changes()
    if not changes:
        return

    min_files = int(os.getenv("REPO_FS_MIN_FILES", "1"))
    if len(changes) < min_files:
        return

    last_signature = cache.get("repo_workflow.last_fs_signature")
    signature = "|".join(changes)
    if signature == last_signature:
        return

    cooldown = int(os.getenv("REPO_FS_COOLDOWN_SECONDS", "300"))
    last_ts = cache.get("repo_workflow.last_fs_ts") or 0
    now_ts = int(datetime.utcnow().timestamp())
    if (now_ts - int(last_ts)) < cooldown:
        return

    cache.set("repo_workflow.last_fs_signature", signature)
    cache.set("repo_workflow.last_fs_ts", now_ts)

    event = {
        "changes": changes[:20],
        "count": len(changes),
        "source": "fs",
        "timestamp": datetime.utcnow().replace(microsecond=0).isoformat(),
    }
    ttl_seconds = int(os.getenv("REPO_WORKFLOW_TTL_SECONDS", "7200"))
    cache.set("repo_workflow.last_event", event, ttl=ttl_seconds)
    print(f"[Worker] Repo filesystem watcher triggered: {event['count']} file(s) changed")
