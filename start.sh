#!/usr/bin/env bash


set -e
set -o pipefail

WSL_CHECKS="${WSL_CHECKS:-0}"
export WSL_CHECKS

echo "Setting up virtual environment..."
cd "$(dirname "$0")" || exit 1

<<<'PY'
import sys
echo "Using virtual environment: $VENV_DIR"
if [ "${PPP_VENV_SKIP_INSTALL:-0}" != "1" ]; then
  "$VENV_PY" -m pip install -r requirements.txt >/dev/null 2>&1
else
  echo "Skipping dependency install (PPP_VENV_SKIP_INSTALL=1)."
fi
PY

PYTHON_CHECKS="${PYTHON_CHECKS:-1}"
export PY_CHECKS="$PYTHON_CHECKS"


if $PY_CHECKS; then


PYTHON_BIN="${PPP_PYTHON_BIN:-}"
if [ -z "$PYTHON_BIN" ]; then
  for candidate in python3 python; do
    if command -v "$candidate" >/dev/null 2>&1; then
      PYTHON_BIN="$candidate"
      break
    fi
  done
fi
if [ -z "$PYTHON_BIN" ]; then
  echo "Python not found. Attempting install via apt..."
  if command -v apt-get >/dev/null 2>&1; then
    if command -v sudo >/dev/null 2>&1; then
      sudo apt-get update
      sudo apt-get install -y python3 python3-venv python3-pip
    else
      apt-get update
      apt-get install -y python3 python3-venv python3-pip
    fi
  else
    echo "apt-get not available. Install python3 or add python to PATH."
    exit 1
  fi
  for candidate in python3 python; do
    if command -v "$candidate" >/dev/null 2>&1; then
      PYTHON_BIN="$candidate"
      break
    fi
  done
  if [ -z "$PYTHON_BIN" ]; then
    echo "Python install failed. Install python3 or add python to PATH."
    exit 1
  fi
fi
echo "Using Python: $PYTHON_BIN"
fi

LLM_CHECKS="${LLM_CHECKS:-1}"
export LLM_CHECKS="$LLM_CHECKS"
echo "Configuring LLM settings..."

if LLM_CHECKS; then
  echo "Performing LLM configuration checks..."


if [ -z "${PPP_LLM_FORMAT:-}" ]; then
  export PPP_LLM_FORMAT="openai"
  echo 'PPP_LLM_FORMAT not set, defaulting to "openai"'
fi
if [ -z "${PPP_LLM_ENDPOINT:-}" ]; then
  export PPP_LLM_ENDPOINT="http://127.0.0.1:1234/v1/chat/completions"
  echo 'PPP_LLM_ENDPOINT not set, defaulting to "http://127.0.0.1:1234/v1/chat/completions"'
fi
if [ -z "${PPP_LLM_MODEL:-}" ]; then
  export PPP_LLM_MODEL="openai/gpt-oss-20b"
  echo 'PPP_LLM_MODEL not set, defaulting to "openai/gpt-oss-20b"'
fi
if [ -z "${PPP_LLM_RETRIES:-}" ]; then
  export PPP_LLM_RETRIES="3"
fi
if [ -z "${PPP_LLM_RETRY_DELAY:-}" ]; then
  export PPP_LLM_RETRY_DELAY="2"
fi
if [ -z "${PPP_LLM_ENDPOINT_FALLBACK:-}" ]; then
  export PPP_LLM_ENDPOINT_FALLBACK=""
fi
if [ -z "${PPP_LLM_HEALTH_ENDPOINT:-}" ]; then
  export PPP_LLM_HEALTH_ENDPOINT=""
fi

ppp_check_endpoint() {
  local endpoint="$1"
  "$PYTHON_BIN" - "$endpoint" "$PPP_LLM_FORMAT" "$PPP_LLM_HEALTH_ENDPOINT" <<'PY'
import sys
import urllib.parse
import urllib.request

endpoint = sys.argv[1] if len(sys.argv) > 1 else ""
fmt = sys.argv[2] if len(sys.argv) > 2 else ""
health = sys.argv[3] if len(sys.argv) > 3 else ""

if not health:
    try:
        parsed = urllib.parse.urlparse(endpoint)
        port = parsed.port
        if port is None:
            port = 443 if parsed.scheme == "https" else 80
        base = f"{parsed.scheme}://{parsed.hostname}:{port}"
    except Exception:
        base = endpoint
    if fmt == "openai":
        health = base + "/v1/models"
    elif fmt == "ollama":
        health = base + "/api/tags"
    else:
        health = endpoint

print(f'Checking LLM health at "{health}"')
try:
    req = urllib.request.Request(health, method="GET")
    with urllib.request.urlopen(req, timeout=3) as resp:
        code = resp.getcode() or 0
    sys.exit(0 if 200 <= code < 500 else 1)
except Exception:
    sys.exit(1)
PY
}


echo "Starting LLM.."
PPP_LLM_TOTAL=3
PPP_LLM_MISSING=0
if [ -z "${PPP_LLM_FORMAT:-}" ]; then PPP_LLM_MISSING=$((PPP_LLM_MISSING + 1)); fi
if [ -z "${PPP_LLM_ENDPOINT:-}" ]; then PPP_LLM_MISSING=$((PPP_LLM_MISSING + 1)); fi
if [ -z "${PPP_LLM_MODEL:-}" ]; then PPP_LLM_MISSING=$((PPP_LLM_MISSING + 1)); fi
PPP_LLM_OK=$((PPP_LLM_TOTAL - PPP_LLM_MISSING))

if [ "$PPP_LLM_MISSING" -gt 0 ]; then
  echo "Something went wrong, only $PPP_LLM_OK of $PPP_LLM_TOTAL were able to start"
  echo "Trying again..."
  echo "Failed...."
else
  PPP_LLM_TRY=0
  PPP_LLM_READY=0
  PPP_LLM_USED_FALLBACK=0
  while [ "$PPP_LLM_TRY" -lt "$PPP_LLM_RETRIES" ]; do
    PPP_LLM_TRY=$((PPP_LLM_TRY + 1))
    if ppp_check_endpoint "$PPP_LLM_ENDPOINT"; then
      PPP_LLM_READY=1
      break
    fi
    if [ "$PPP_LLM_USED_FALLBACK" -eq 0 ] && [ -n "${PPP_LLM_ENDPOINT_FALLBACK:-}" ]; then
      PPP_LLM_USED_FALLBACK=1
      export PPP_LLM_ENDPOINT="$PPP_LLM_ENDPOINT_FALLBACK"
      echo "Falling back to \"$PPP_LLM_ENDPOINT\""
    fi
    if [ "$PPP_LLM_TRY" -lt "$PPP_LLM_RETRIES" ]; then
      echo "Something went wrong, LLM endpoint not reachable (attempt $PPP_LLM_TRY of $PPP_LLM_RETRIES)."
      echo "Trying again..."
      sleep "$PPP_LLM_RETRY_DELAY"
    fi
  done
  if [ "$PPP_LLM_READY" -eq 1 ]; then
    echo "All $PPP_LLM_TOTAL LLM settings are configured."
  else
    echo "Failed...."
  fi
fi


echo "----success-----"
if [ -n "${PPP_LLM_FORMAT:-}" ]; then echo "PPP_LLM_FORMAT"; fi
if [ -n "${PPP_LLM_ENDPOINT:-}" ]; then echo "PPP_LLM_ENDPOINT"; fi
if [ -n "${PPP_LLM_MODEL:-}" ]; then echo "PPP_LLM_MODEL"; fi
echo "----failed-----"
if [ -z "${PPP_LLM_FORMAT:-}" ]; then echo "PPP_LLM_FORMAT"; fi
if [ -z "${PPP_LLM_ENDPOINT:-}" ]; then echo "PPP_LLM_ENDPOINT"; fi
if [ -z "${PPP_LLM_MODEL:-}" ]; then echo "PPP_LLM_MODEL"; fi
echo "----------------"
echo "Current values;"
echo "PPP_LLM_FORMAT = \"${PPP_LLM_FORMAT:-}\""
echo "PPP_LLM_ENDPOINT = \"${PPP_LLM_ENDPOINT:-}\""
echo "PPP_LLM_MODEL = \"${PPP_LLM_MODEL:-}\""


fi

if [ "$PY_CHECKS" = "1" ] || [ "$WSL_CHECKS" = "1" ] || [ "$LLM_CHECKS" = "1" ]; then
WSL_INIT_APPS="${WSL_INIT_APPS:-0}"
export WSL_INIT_APPS="$WSL_INIT_APPS"
fi

if WSL_INIT_APPS; then

echo "Starting server..."
cd "$(dirname "$0")" || exit 1
VENV_DIR="${PPP_VENV_DIR:-.venv}"
VENV_PY="$VENV_DIR/bin/python"
if [ ! -x "$VENV_PY" ]; then
  echo "Creating virtual environment at $VENV_DIR"
  "$PYTHON_BIN" -m venv "$VENV_DIR"
fi
if [ ! -x "$VENV_PY" ]; then
  echo "Virtual environment creation failed."
  exit 1
fi

if [ "${PPP_CI_ONLY:-0}" = "1" ]; then
  echo "CI check complete; skipping server start."
  exit 0
fi
echo "Checking for updates..."
"$VENV_PY" - <<'PY'
from app import create_app

app, socketio = create_app()

if __name__ == "__main__":
    socketio.run(app, host="0.0.0.0", port=5000, debug=True)
PY

fi

if [ -n "${CI:-}" ]; then
  exit 0
fi
echo "Server stopped. Press Enter to exit..."
read -r
