#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"
cd "$REPO_ROOT"

DOCTOR_EXIT_OK=0
DOCTOR_EXIT_DB=2
DOCTOR_EXIT_SMOKECHECK=3
DOCTOR_EXIT_PYTHON=4

resolve_python() {
  if [ -n "${DOCTOR_PYTHON_BIN:-}" ] && command -v "${DOCTOR_PYTHON_BIN}" >/dev/null 2>&1; then
    printf '%s\n' "${DOCTOR_PYTHON_BIN}"
    return 0
  fi
  if [ -x "$REPO_ROOT/.venv/bin/python" ]; then
    printf '%s\n' "$REPO_ROOT/.venv/bin/python"
    return 0
  fi
  if [ -x "$REPO_ROOT/.venv/Scripts/python.exe" ]; then
    printf '%s\n' "$REPO_ROOT/.venv/Scripts/python.exe"
    return 0
  fi
  command -v python3 >/dev/null 2>&1 && { printf '%s\n' python3; return 0; }
  command -v python >/dev/null 2>&1 && { printf '%s\n' python; return 0; }
  return 1
}

resolve_smokecheck_bin() {
  if [ -n "${DOCTOR_SMOKECHECK_BIN:-}" ] && command -v "${DOCTOR_SMOKECHECK_BIN}" >/dev/null 2>&1; then
    printf '%s\n' "${DOCTOR_SMOKECHECK_BIN}"
    return 0
  fi
  resolve_python
}

echo "==> Launcher status"
bash "$REPO_ROOT/shell/scripts/list_servers.sh"

python_bin="$(resolve_python || true)"
if [ -z "$python_bin" ]; then
  echo
  echo "Doctor: no Python interpreter available for DB status or smokecheck."
  exit "$DOCTOR_EXIT_PYTHON"
fi

echo
echo "==> DB repair status"
db_payload="${DOCTOR_DB_STATUS_JSON:-}"
if [ -z "$db_payload" ]; then
  db_payload="$("$python_bin" "$REPO_ROOT/scripts/db_repair.py" status)"
fi
printf '%s\n' "$db_payload"

db_readable="$(
  PAYLOAD="$db_payload" "$python_bin" - <<'PY'
import json
import os

payload = json.loads(os.environ["PAYLOAD"])
print(str(bool(payload.get("readable"))).lower())
PY
)"

doctor_exit="$DOCTOR_EXIT_OK"
if [ "$db_readable" != "true" ]; then
  echo "Doctor: DB is unreadable. Rebuild with ./.venv/bin/python scripts/db_repair.py rebuild --yes"
  doctor_exit="$DOCTOR_EXIT_DB"
fi

if [ "${DOCTOR_SKIP_SMOKECHECK:-0}" = "1" ]; then
  echo
  echo "Doctor: smokecheck skipped (DOCTOR_SKIP_SMOKECHECK=1)"
  exit "$doctor_exit"
fi

echo
echo "==> Smokecheck"
smokecheck_bin="$(resolve_smokecheck_bin || true)"
if [ -z "$smokecheck_bin" ]; then
  echo "Doctor: no Python interpreter available for smokecheck."
  exit "$DOCTOR_EXIT_PYTHON"
fi
set +e
"$smokecheck_bin" "$REPO_ROOT/scripts/smokecheck.py"
smokecheck_exit=$?
set -e
if [ "$smokecheck_exit" -ne 0 ]; then
  echo "Doctor: smokecheck failed with exit code $smokecheck_exit"
  exit "$DOCTOR_EXIT_SMOKECHECK"
fi

exit "$doctor_exit"
