#!/usr/bin/env bash
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

actions=()
pass_args=()
debug_flag=0
test_flag=0
show_help=0

for arg in "$@"; do
  case "$arg" in
    --install|install)
      actions+=("install")
      ;;
    --start|start)
      actions+=("start")
      ;;
    --stop|stop)
      actions+=("stop")
      ;;
    --list|list)
      actions+=("list")
      ;;
    --doctor|doctor)
      actions+=("doctor")
      ;;
    --debug|debug)
      debug_flag=1
      ;;
    --test|test)
      test_flag=1
      ;;
    --help|-h)
      show_help=1
      ;;
    *)
      pass_args+=("$arg")
      ;;
  esac
done

if [ "$show_help" = "1" ]; then
  cat <<'EOF'
Usage: bash App.sh [--start] [--stop] [--list] [--doctor] [--install] [--debug] [--test]

Examples:
  bash App.sh --start
  bash App.sh --list --stop
  bash App.sh --doctor
  bash App.sh --install --start
EOF
  exit 0
fi

if [ "${#actions[@]}" -eq 0 ]; then
  actions=("start")
fi

prepare_runtime_env() {
  local is_debug is_installed is_test
  is_debug="${IS_DEBUG:-0}"
  is_installed="${IS_INSTALLED:-}"
  is_test="${IS_TEST:-0}"

  if [ "$debug_flag" = "1" ]; then
    is_debug=1
  fi
  if [ "$test_flag" = "1" ]; then
    is_test=1
  fi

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
}

run_install() {
  bash "$REPO_ROOT/shell/install.sh"
}

start_ollama() {
  # Start Ollama LLM server if available (required for PPP AI bot)
  if command -v ollama >/dev/null 2>&1; then
    echo "Starting Ollama LLM server..."
    ollama serve &
    sleep 2
  elif [ -f "C:\\Users\\sebas\\AppData\\Local\\Programs\\Ollama\\ollama.exe" ]; then
    echo "Starting Ollama LLM server..."
    "C:\\Users\\sebas\\AppData\\Local\\Programs\\Ollama\\ollama.exe" serve &
    sleep 2
  fi
}

run_start() {
  prepare_runtime_env

  if [ "$IS_DEBUG" = "1" ]; then
    bash "$REPO_ROOT/shell/startDebugSession.sh" "${pass_args[@]}"
    return
  fi

  # Start Ollama for PPP AI bot
  start_ollama

  # Launch the Windows .exe on Windows shells; otherwise fall back to bash.
  local is_wsl=0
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
}

run_stop() {
  bash "$REPO_ROOT/shell/scripts/stop_servers.sh"
}

run_list() {
  bash "$REPO_ROOT/shell/scripts/list_servers.sh"
}

run_doctor() {
  bash "$REPO_ROOT/shell/scripts/doctor.sh"
}

for action in "${actions[@]}"; do
  case "$action" in
    install)
      run_install
      ;;
    start)
      run_start
      ;;
    stop)
      run_stop
      ;;
    list)
      run_list
      ;;
    doctor)
      run_doctor
      ;;
  esac
done
