#!/usr/bin/env bash
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$REPO_ROOT"

missing=0
for f in .vscode/mcp.json .vscode/Lol.json .vscode/extensions.json .vscode/settings.json; do
  if [ ! -f "$f" ]; then
    echo "Missing $f"
    missing=1
  fi
done

if [ "$missing" -ne 0 ]; then
  exit 1
fi

echo "config_check ok"
