#!/usr/bin/env bash
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$REPO_ROOT"

MODE="install"
if [ "${1:-}" = "--check" ] || [ "${1:-}" = "check" ]; then
  MODE="check"
  shift
fi

CONFIG_PATH="${INSTALL_CONFIG:-$REPO_ROOT/shell/config/install_config.yaml}"
if [ ! -f "$CONFIG_PATH" ]; then
  fallback="$REPO_ROOT/shell/config/installtion_config.yaml"
  if [ -f "$fallback" ]; then
    CONFIG_PATH="$fallback"
  fi
fi

if [ ! -f "$CONFIG_PATH" ]; then
  echo "Install config not found. Set INSTALL_CONFIG to a valid path." >&2
  exit 1
fi

PYTHON_BIN="${PYTHON_BIN:-}"
if [ -z "$PYTHON_BIN" ]; then
  for candidate in python3 python; do
    if command -v "$candidate" >/dev/null 2>&1; then
      PYTHON_BIN="$candidate"
      break
    fi
  done
fi

if [ -z "$PYTHON_BIN" ]; then
  echo "Python not found. Install Python or set PYTHON_BIN." >&2
  exit 1
fi

DENO_BIN="${DENO_BIN:-deno}"
if [ "${IS_TEST:-0}" != "1" ]; then
  if ! command -v "$DENO_BIN" >/dev/null 2>&1; then
    if [ "$DENO_BIN" != "deno" ]; then
      echo "DENO_BIN is set to '$DENO_BIN' but not found." >&2
      exit 1
    fi
    if ! command -v unzip >/dev/null 2>&1 && ! command -v 7z >/dev/null 2>&1; then
      if command -v apt-get >/dev/null 2>&1; then
        echo "Installing unzip (required by Deno installer)..."
        sudo apt-get update
        sudo apt-get install -y unzip
      elif command -v dnf >/dev/null 2>&1; then
        echo "Installing unzip (required by Deno installer)..."
        sudo dnf install -y unzip
      elif command -v pacman >/dev/null 2>&1; then
        echo "Installing unzip (required by Deno installer)..."
        sudo pacman -Sy --noconfirm unzip
      elif command -v apk >/dev/null 2>&1; then
        echo "Installing unzip (required by Deno installer)..."
        sudo apk add --no-cache unzip
      else
        echo "Either unzip or 7z is required to install Deno." >&2
        exit 1
      fi
    fi
    if command -v curl >/dev/null 2>&1; then
      curl -fsSL https://deno.land/install.sh | sh
    elif command -v wget >/dev/null 2>&1; then
      wget -qO- https://deno.land/install.sh | sh
    else
      echo "Neither curl nor wget is available to install Deno." >&2
      exit 1
    fi
    export DENO_INSTALL="${DENO_INSTALL:-$HOME/.deno}"
    export PATH="$DENO_INSTALL/bin:$PATH"
    if ! command -v deno >/dev/null 2>&1; then
      echo "Deno still not found after install." >&2
      exit 1
    fi
  fi
fi

install_check() {
  "$PYTHON_BIN" - "$CONFIG_PATH" <<'PY'
import hashlib
import json
import os
import shutil
import sys

config_path = sys.argv[1]
repo_root = os.environ.get("REPO_ROOT", os.getcwd())

with open(config_path, "r", encoding="utf-8") as fh:
    config = json.load(fh)

active = {
    "debug": os.getenv("IS_DEBUG", "0") == "1",
    "test": os.getenv("IS_TEST", "0") == "1",
    "build": os.getenv("IS_BUILD", "0") == "1",
    "prod": os.getenv("IS_PROD", "0") == "1",
}
if not any(active.values()):
    active["prod"] = True


def is_abs(path: str) -> bool:
    if os.path.isabs(path):
        return True
    return len(path) > 1 and path[1] == ":"


def is_required(required):
    if not isinstance(required, dict):
        return True
    for mode, enabled in active.items():
        if enabled and str(required.get(mode, 0)) in ("1", "true", "True"):
            return True
    return False


def resolve_path(path: str) -> str:
    if is_abs(path):
        return path
    return os.path.join(repo_root, path)


missing = []
for item in config.get("install", []):
    if not isinstance(item, dict):
        continue
    name = item.get("name", "item")
    if not is_required(item.get("required")):
        continue

    kind = item.get("kind", "path")
    if kind == "command":
        env_key = item.get("env")
        env_val = os.getenv(env_key, "") if env_key else ""
        if env_val:
            if (is_abs(env_val) or os.path.sep in env_val) and not os.path.exists(env_val):
                missing.append(f"{name} (env {env_key} not found: {env_val})")
                continue
            if shutil.which(env_val) or os.path.exists(env_val):
                continue
        commands = item.get("commands")
        if not commands:
            command = item.get("command") or env_val
            commands = [command] if command else []
        if not commands:
            missing.append(f"{name} (command missing)")
            continue
        found_cmd = False
        for command in commands:
            if not command:
                continue
            if shutil.which(command) or os.path.exists(command):
                found_cmd = True
                break
        if not found_cmd:
            missing.append(f"{name} (command not found: {commands})")
        continue

    paths = item.get("paths")
    if not paths:
        path = item.get("path")
        if path:
            paths = [path]
    if not paths:
        missing.append(f"{name} (path missing)")
        continue

    path_type = item.get("path_type")
    found = None
    for path in paths:
        candidate = resolve_path(path)
        if path_type == "dir":
            ok = os.path.isdir(candidate)
        else:
            ok = os.path.exists(candidate)
        if ok:
            found = candidate
            break
    if not found:
        missing.append(f"{name} (missing: {paths})")
        continue

    if kind == "stamp":
        hash_from = item.get("hash_from")
        if not hash_from:
            continue
        source_path = resolve_path(hash_from)
        if not os.path.isfile(source_path):
            missing.append(f"{name} (hash source missing: {hash_from})")
            continue
        h = hashlib.sha256()
        with open(source_path, "rb") as fh:
            h.update(fh.read())
        expected = h.hexdigest()
        try:
            with open(found, "r", encoding="utf-8") as fh:
                stamp = json.load(fh)
        except (OSError, ValueError):
            stamp = None
        if not isinstance(stamp, dict) or stamp.get("requirements_sha256") != expected:
            missing.append(f"{name} (stamp mismatch)")

if missing:
    print("install_check: missing requirements:")
    for item in missing:
        print(f"- {item}")
    sys.exit(1)

print("install_check: ok")
PY
}

if [ "$MODE" = "check" ]; then
  install_check
  exit $?
fi

VENV_DIR="${VENV_DIR:-$REPO_ROOT/.venv}"
REQ_FILE="${REQ_FILE:-$REPO_ROOT/requirements.txt}"

if [ ! -d "$VENV_DIR" ]; then
  "$PYTHON_BIN" -m venv "$VENV_DIR"
fi

if [ -f "$VENV_DIR/Scripts/python.exe" ]; then
  VENV_PY="$VENV_DIR/Scripts/python.exe"
else
  VENV_PY="$VENV_DIR/bin/python"
fi

if [ ! -x "$VENV_PY" ]; then
  echo "Virtualenv python not found at $VENV_PY." >&2
  exit 1
fi

if [ ! -f "$REQ_FILE" ]; then
  echo "Requirements file not found at $REQ_FILE." >&2
  exit 1
fi

if [ "${VENV_SKIP_INSTALL:-0}" != "1" ]; then
  "$VENV_PY" -m pip install -r "$REQ_FILE"
else
  echo "Skipping dependency install (VENV_SKIP_INSTALL=1)."
fi

STAMP_FILE="${STAMP_FILE:-$REPO_ROOT/shell/install/.install_stamp}"
"$VENV_PY" - "$REQ_FILE" "$STAMP_FILE" <<'PY'
import hashlib
import json
import os
import sys
from datetime import datetime, timezone

req_path = sys.argv[1]
stamp_path = sys.argv[2]

h = hashlib.sha256()
with open(req_path, "rb") as fh:
    h.update(fh.read())

data = {
    "requirements_path": os.path.abspath(req_path),
    "requirements_sha256": h.hexdigest(),
    "updated_at": datetime.now(timezone.utc).isoformat(),
    "python": sys.executable,
}

os.makedirs(os.path.dirname(stamp_path), exist_ok=True)
with open(stamp_path, "w", encoding="utf-8") as out:
    json.dump(data, out, ensure_ascii=True, indent=2)

print(stamp_path)
PY
