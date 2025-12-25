#!/usr/bin/env bash
set -euo pipefail

usage() {
  cat <<'USAGE'
Usage: debugLogToJson.sh [log_file] [output_file]
Converts the latest debug log (default: most recent start-*.log in shell/logs)
into JSON for post-debug analysis.
USAGE
}

if [[ "${1:-}" == "-h" || "${1:-}" == "--help" ]]; then
  usage
  exit 0
fi

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"
cd "$REPO_ROOT"

LOG_DIR="${LOG_DIR:-$REPO_ROOT/shell/logs}"
LOG_FILE="${1:-}"
OUT_FILE="${2:-}"

if [ -n "$LOG_FILE" ] && [ ! -f "$LOG_FILE" ] && [ -f "$REPO_ROOT/$LOG_FILE" ]; then
  LOG_FILE="$REPO_ROOT/$LOG_FILE"
fi

if [ -z "$LOG_FILE" ]; then
  if [ -d "$LOG_DIR" ]; then
    LOG_FILE="$(ls -t "$LOG_DIR"/start-*.log 2>/dev/null | head -n 1 || true)"
  fi
fi

if [ -z "$LOG_FILE" ] || [ ! -f "$LOG_FILE" ]; then
  echo "Log file not found. Pass a log file path or set LOG_DIR." >&2
  exit 1
fi

if [ -z "$OUT_FILE" ]; then
  OUT_FILE="${LOG_FILE%.log}.json"
fi

if [ -z "$OUT_FILE" ]; then
  echo "Output path could not be determined." >&2
  exit 1
fi

OUT_DIR="$(dirname "$OUT_FILE")"
if [ -n "$OUT_DIR" ] && [ ! -d "$OUT_DIR" ]; then
  mkdir -p "$OUT_DIR"
fi

PYTHON_BIN="${PYTHON_BIN:-python3}"
if ! command -v "$PYTHON_BIN" >/dev/null 2>&1; then
  PYTHON_BIN="python"
fi
if ! command -v "$PYTHON_BIN" >/dev/null 2>&1; then
  echo "Python not found. Install Python or set PYTHON_BIN." >&2
  exit 1
fi

"$PYTHON_BIN" - "$LOG_FILE" "$OUT_FILE" <<'PY'
import json
import re
import sys
from datetime import datetime

log_path = sys.argv[1]
out_path = sys.argv[2]

ansi_re = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")
ts_re = re.compile(r"\[(\d{2}/[A-Za-z]{3}/\d{4} \d{2}:\d{2}:\d{2})\]")

records = []
with open(log_path, "r", encoding="utf-8", errors="replace") as fh:
    for idx, line in enumerate(fh, start=1):
        raw = line.rstrip("\r\n")
        cleaned = ansi_re.sub("", raw)
        timestamp = None
        match = ts_re.search(cleaned)
        if match:
            try:
                timestamp = datetime.strptime(match.group(1), "%d/%b/%Y %H:%M:%S").isoformat()
            except ValueError:
                timestamp = None

        records.append({
            "line": idx,
            "timestamp": timestamp,
            "message": cleaned,
        })

with open(out_path, "w", encoding="utf-8") as out:
    json.dump(records, out, ensure_ascii=True, indent=2)

print(out_path)
PY
