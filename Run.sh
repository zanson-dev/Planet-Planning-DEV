#!/usr/bin/env bash
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

action="${1:-}"
if [ "$action" = "--install" ] || [ "$action" = "install" ]; then
  bash "$REPO_ROOT/shell/install.sh"
  exit $?
fi

is_debug="${IS_DEBUG:-0}"
is_installed="${IS_INSTALLED:-}"
is_test="${IS_TEST:-0}"

if [ -z "${IS_INSTALLED+x}" ]; then
  if bash "$REPO_ROOT/shell/install.sh" --check >/dev/null 2>&1; then
    is_installed=1
  else
    is_installed=0
  fi
fi

export IS_DEBUG="$is_debug"
export IS_INSTALLED="${is_installed:-0}"
export IS_TEST="$is_test"

if [ -d "$HOME/.deno/bin" ] && ! command -v deno >/dev/null 2>&1; then
  export DENO_INSTALL="${DENO_INSTALL:-$HOME/.deno}"
  export PATH="$DENO_INSTALL/bin:$PATH"
fi

if [ "$is_installed" = "1" ]; then
  export VENV_SKIP_INSTALL=1
fi
if [ "$is_test" = "1" ]; then
  export CI_ONLY=1
fi

if [ "$is_debug" = "1" ]; then
  bash "$REPO_ROOT/shell/startDebugSession.sh" "$@"
  exit 0
fi

# Launch the Windows .exe on Windows shells; otherwise fall back to bash.
is_wsl=0
if [ -n "${WSL_INTEROP:-}" ] || grep -qi microsoft /proc/version 2>/dev/null; then
  is_wsl=1
fi

case "$(uname -s 2>/dev/null)" in
  MINGW*|MSYS*|CYGWIN*)
    WIN_EXE="C:\\Users\\sebas\\Documents\\Code\\Kalkyl\\shell\\planetplanner.exe"
    cmd.exe /c "$WIN_EXE"
    ;;
  *)
    if [ "$is_wsl" = "1" ] && command -v cmd.exe >/dev/null 2>&1; then
      WIN_EXE="C:\\Users\\sebas\\Documents\\Code\\Kalkyl\\shell\\planetplanner.exe"
      set +e
      cmd.exe /c "$WIN_EXE"
      cmd_status=$?
      set -e
      if [ "$cmd_status" -ne 0 ]; then
        echo "Windows interop failed (cmd.exe exit $cmd_status); falling back to bash."
        bash "$REPO_ROOT/shell/scripts/start.sh"
      fi
    else
      bash "$REPO_ROOT/shell/scripts/start.sh"
    fi
    ;;
esac
