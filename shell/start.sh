#!/usr/bin/env bash

set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT_DIR"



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
  echo "Python not found. Install python3 or set PYTHON_BIN."
  exit 1
fi

VENV_DIR="${VENV_DIR:-.venv}"
VENV_PY="$VENV_DIR/bin/python"
if [ ! -x "$VENV_PY" ]; then
  "$PYTHON_BIN" -m venv "$VENV_DIR"
fi

if [ "${VENV_SKIP_INSTALL:-0}" != "1" ]; then
  "$VENV_PY" -m pip install -r requirements.txt
else
  echo "Skipping dependency install (VENV_SKIP_INSTALL=1)."
fi

if [ "${CI_ONLY:-0}" = "1" ]; then
  echo "CI-only mode; skipping server start."
  exit 0
fi

DENO_BIN="${DENO_BIN:-deno}"
if ! command -v "$DENO_BIN" >/dev/null 2>&1; then
  echo "Deno not found. Install Deno or set DENO_BIN."
  exit 1
fi

"$DENO_BIN" run --allow-net --allow-read --allow-env app/deno_server.ts
