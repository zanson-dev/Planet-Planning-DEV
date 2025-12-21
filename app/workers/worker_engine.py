import time
import threading
from config import WORKER_INTERVAL_SECONDS
from workers.jobs import cleanup_cache, auto_progress_update, send_task_reminders


def worker_loop():
    print("[Worker] Background worker started.")

    while True:
        try:
            # Run periodic jobs
            cleanup_cache()
            auto_progress_update()
            send_task_reminders()
        except Exception as e:
            print("[Worker][Error]", e)

        time.sleep(WORKER_INTERVAL_SECONDS)


def start_worker():
    """Start the worker in a background daemon thread."""
    t = threading.Thread(target=worker_loop, daemon=True)
    t.start()
    print("[Worker] Worker thread launched.")