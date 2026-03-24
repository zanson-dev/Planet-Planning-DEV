#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"
cd "$REPO_ROOT"

FLASK_PORT="${FLASK_PORT:-5000}"
<<<<<<< Updated upstream
DENO_PORT="${DENO_PORT:-8000}"
=======
>>>>>>> Stashed changes
FLASK_HOST="${FLASK_HOST:-127.0.0.1}"
WINDOWS_REPO_ROOT=""
if command -v wslpath >/dev/null 2>&1; then
  WINDOWS_REPO_ROOT="$(wslpath -w "$REPO_ROOT" 2>/dev/null || true)"
fi

truncate() {
  local text="$1"
  local limit="${2:-200}"
  if [ ${#text} -le "$limit" ]; then
    printf '%s' "$text"
  else
    printf '%s...' "${text:0:$limit}"
  fi
}

get_pids_for_port() {
  local port="$1"
  local pids=""

  if command -v ss >/dev/null 2>&1; then
    pids="$(ss -ltnp 2>/dev/null | awk -v p=":$port" '$1=="LISTEN" && $4 ~ p {for (i=1;i<=NF;i++) if ($i ~ /pid=/){match($i,/pid=([0-9]+)/,m); if (m[1]) print m[1]}}')"
  elif command -v lsof >/dev/null 2>&1; then
    pids="$(lsof -n -P -iTCP:"$port" -sTCP:LISTEN 2>/dev/null | awk 'NR>1 {print $2}')"
  elif command -v netstat >/dev/null 2>&1; then
    pids="$(netstat -ltnp 2>/dev/null | awk -v p=":$port" '$4 ~ p {split($7,a,"/"); if (a[1] != "-") print a[1]}')"
  fi

printf '%s\n' "$pids"
}

get_cmdline() {
  local pid="$1"
  if [ -r "/proc/$pid/cmdline" ]; then
    tr '\0' ' ' < "/proc/$pid/cmdline"
  else
    ps -p "$pid" -o command= 2>/dev/null || true
  fi
}

list_connections() {
  local role="$1"
  shift
  local pids="$1"
  if [ -z "$pids" ]; then
    echo "$role: no listeners"
    return
  fi
  while IFS= read -r pid; do
    [ -z "$pid" ] && continue
    local cmd
    cmd="$(get_cmdline "$pid")"
    echo "$role: PID=$pid CMD=$(truncate "$cmd")"
  done <<< "$pids"
}

find_windows_runpy_processes() {
  if [ -z "$WINDOWS_REPO_ROOT" ] || ! command -v cmd.exe >/dev/null 2>&1; then
    return 0
  fi

  local ps_cmd
  ps_cmd="\$repo = \$env:WINDOWS_REPO_ROOT; Get-CimInstance Win32_Process | Where-Object { \$_.Name -eq 'python.exe' -and \$_.CommandLine -like '*run.py*' -and \$_.CommandLine -like \"*\$repo*\" } | ForEach-Object { Write-Output (\$_.ProcessId.ToString() + '|' + \$_.CommandLine) }"
  WINDOWS_REPO_ROOT="$WINDOWS_REPO_ROOT" cmd.exe /c powershell -NoProfile -Command "$ps_cmd" 2>/dev/null | tr -d '\r'
}

python_for_json() {
  local candidates=()
  if [ -x "$REPO_ROOT/.venv/bin/python" ]; then
    candidates+=("$REPO_ROOT/.venv/bin/python")
  fi
  if [ -x "$REPO_ROOT/.venv/Scripts/python.exe" ]; then
    candidates+=("$REPO_ROOT/.venv/Scripts/python.exe")
  fi
  candidates+=(python3 python)
  local candidate
  for candidate in "${candidates[@]}"; do
    if command -v "$candidate" >/dev/null 2>&1; then
      printf '%s\n' "$candidate"
      return 0
    fi
  done
  return 1
}

show_health_summary() {
  local health_url="http://${FLASK_HOST}:${FLASK_PORT}/__health.json"
  if ! command -v curl >/dev/null 2>&1; then
    return 0
  fi
  local python_bin
  python_bin="$(python_for_json)" || return 0

  local payload
  payload="$(curl --silent --show-error --max-time 2 "$health_url" 2>/dev/null || true)"
  [ -z "$payload" ] && return 0

  local summary
  summary="$(PAYLOAD="$payload" "$python_bin" - <<'PY'
import json
import os

raw = (os.getenv("PAYLOAD") or "").strip()
if not raw:
    raise SystemExit(0)
try:
    payload = json.loads(raw)
except Exception:
    raise SystemExit(0)

summary = payload.get("summary") or {}
warnings = payload.get("warnings") or []
components = ",".join(
    sorted({str(item.get("component") or "unknown") for item in warnings[:5]})
)
print(
    f"health.ok={payload.get('ok')} "
    f"failed_checks={summary.get('failed_checks', 0)} "
    f"warnings={summary.get('warning_count', len(warnings))} "
    f"warning_components={components or '-'}"
)
PY
)"
  if [ -n "$summary" ]; then
    echo "Health: $summary"
  fi
  return 0
}

show_db_status() {
  local python_bin
  python_bin="$(python_for_json)" || return 0

  local payload
  payload="$("$python_bin" "$REPO_ROOT/scripts/db_repair.py" status 2>/dev/null || true)"
  [ -z "$payload" ] && return 0

  local summary
  summary="$(PAYLOAD="$payload" "$python_bin" - <<'PY'
import json
import os

raw = (os.getenv("PAYLOAD") or "").strip()
if not raw:
    raise SystemExit(0)
try:
    payload = json.loads(raw)
except Exception:
    raise SystemExit(0)

readable = payload.get("readable")
table_count = payload.get("table_count", 0)
error = str(payload.get("error") or "").strip() or "-"
print(f"readable={readable} tables={table_count} error={error}")
PY
)"
  if [ -n "$summary" ]; then
    echo "DB: $summary"
    case "$summary" in
      *"readable=False"*)
        echo "DB Repair: run ./.venv/bin/python scripts/db_repair.py rebuild --yes"
        ;;
    esac
  fi
  return 0
}

flask_pids="$(get_pids_for_port "$FLASK_PORT")"
<<<<<<< Updated upstream
deno_pids="$(get_pids_for_port "$DENO_PORT")"
=======
>>>>>>> Stashed changes
windows_matches="$(find_windows_runpy_processes || true)"
is_running=0
if [ -n "$flask_pids$deno_pids" ]; then
  is_running=1
fi
if [ -n "$windows_matches" ]; then
  is_running=1
fi
if [ -n "$windows_matches" ]; then
  is_running=1
fi

echo "Repo: $REPO_ROOT"
echo "Flask port: $FLASK_PORT"
echo "Deno port: $DENO_PORT"
echo "is_running=$is_running"
show_db_status

<<<<<<< Updated upstream
list_connections "Flask" "$flask_pids"
list_connections "Deno" "$deno_pids"
if [ "$is_running" = "1" ]; then
  show_health_summary
fi
=======
list_connections "$flask_pids"
if [ "$is_running" = "1" ]; then
  show_health_summary
fi

if [ -n "$windows_matches" ]; then
  echo "Windows run.py processes:"
  while IFS='|' read -r pid cmd; do
    [ -z "$pid" ] && continue
    echo "Windows Flask: PID=$pid CMD=$(truncate "$cmd")"
  done <<< "$windows_matches"
fi
>>>>>>> Stashed changes

if [ -n "$windows_matches" ]; then
  echo "Windows run.py processes:"
  while IFS='|' read -r pid cmd; do
    [ -z "$pid" ] && continue
    echo "Windows Flask: PID=$pid CMD=$(truncate "$cmd")"
  done <<< "$windows_matches"
fi

matches="$(pgrep -af 'run.py|deno_server.ts' 2>/dev/null || true)"
if [ -n "$matches" ]; then
  echo "Matched processes:"
  printf '%s\n' "$matches"
fi

exit 0
