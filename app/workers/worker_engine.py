import sqlite3
import threading
import time

from config import DB_FILE, WORKER_INTERVAL_SECONDS, _env_flag
from context_engine import set_context
from workers.jobs import (
    auto_progress_update,
    cleanup_cache,
    send_task_reminders,
    watch_repo_changes,
    watch_repo_working_tree,
    should_run_job,
)


def worker_loop():
    print("[Worker] Background worker started.")
    db = sqlite3.connect(DB_FILE, check_same_thread=False, timeout=5.0)
    db.row_factory = sqlite3.Row
    try:
        db.execute("PRAGMA busy_timeout = 5000")
    except Exception:
        pass
    set_context("db", db)

    while True:
        try:
            # Run periodic jobs
            jobs = [
                ("cleanup_cache", cleanup_cache),
                ("auto_progress_update", auto_progress_update),
                ("send_task_reminders", send_task_reminders),
                ("watch_repo_changes", watch_repo_changes),
                ("watch_repo_working_tree", watch_repo_working_tree),
            ]
            for job_key, job_fn in jobs:
                if should_run_job(job_key):
                    job_fn()
        except Exception as e:
            print("[Worker][Error]", e)

        time.sleep(WORKER_INTERVAL_SECONDS)


def start_worker():
    """Start the worker in a background daemon thread."""
    if not _env_flag("ENABLE_WORKERS", "1"):
        print("[Worker] Workers disabled (ENABLE_WORKERS=0).")
        return
    t = threading.Thread(target=worker_loop, daemon=True)
    t.start()
    print("[Worker] Worker thread launched.")
