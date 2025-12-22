#!/usr/bin/env sh
# usage:
#   ./concat.sh MAPPER=1 ENVVAR=WSL_CHECKS MAPPER=2 ENVVAR=PY_CHECKS

set -eu

if [ "$#" -lt 2 ]; then
  echo "usage: $0 MAPPER=1 ENVVAR=WSL_CHECKS [MAPPER=2 ENVVAR=PY_CHECKS ...]" >&2
  exit 1
fi

json="["
first=1
mapper=""
envvar=""

flush() {
  if [ -n "$mapper" ] && [ -n "$envvar" ]; then
    if [ "$first" -eq 0 ]; then
      json="$json,"
    fi
    json="$json{\"MAPPER\":$mapper,\"ENVVAR\":\"$envvar\"}"
    first=0
    mapper=""
    envvar=""
  fi
}

for pair in "$@"; do
  key=${pair%%=*}
  val=${pair#*=}

  case "$key" in
    MAPPER) mapper="$val" ;;
    ENVVAR) envvar="$val" ;;
  esac

  flush
done

json="$json]"
printf '%s\n' "$json"
