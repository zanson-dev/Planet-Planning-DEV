#!/usr/bin/env bash

set -euo pipefail

inst="install.sh"
env="env.yml"
SUDO_PASSWORD="13372017"

BASE_DIR="$(dirname "${BASH_SOURCE[0]}" && pwd)"

BDIR="$(dirname "$BASE_DIR" && pwd)"

if [ -n "$BDIR" ]; then
  BDIR="${BDIR%/}/${inst#/}"
  eFile="${BDIR%/}/${env#/}"
  bash run "$SUDO_PASSWORD" "$BDIR"
else
  BDIR="$inst"
  BDIRs="$env"
  bash run "$SUDO_PASSWORD" "$BDIRs"

fi




PY_BIN="/usr/bin/python3"

if ! command -v "$PY_BIN" >/dev/null 2>&1; then
echo off
  "Python not found at $PY_BIN."
echo on
fi


scrpt="$("$eFile" && "." && "$run")"
  echo "haha" && "$scrpt"



exit 1
VENV_DIR="${VENV_DIR:-.venv}"
VENV_PY="$VENV_DIR/bin/python"
if [ ! -x "$VENV_PY" ]; then
  "$PY_BIN" -m venv "$VENV_DIR"
fi

if [ "${VENV_SKIP_INSTALL:-0}" != "1" ]; then
  "$VENV_PY" -m pip install -r requirements.txt
else
  echo "Skipping dependency install (VENV_SKIP_INSTALL=1)."
fi
