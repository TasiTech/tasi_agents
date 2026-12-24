#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd -- "${SCRIPT_DIR}/../.." && pwd)"
DEFAULT_ARGS=(--host 127.0.0.1 --port 10706 --reload --workers 20)
PYTHON_RUNTIME_CHECK='import sys; raise SystemExit(0 if (3, 12) <= sys.version_info[:2] < (3, 14) else 1)'

usage() {
  cat <<'EOF'
Usage:
  ./scripts/dev/run_server.sh [APP_ARG...]

Start the backend API/WebSocket service for source development.

Default app arguments:
  --host 127.0.0.1
  --port 10706
  --reload
  --workers 20

Python resolution order:
  1. .venv/bin/python under the repository root
  2. uv run python
  3. python3
  4. python

Arguments:
  APP_ARG
      Any extra argument is appended to `python -m src.app` after the defaults.
      Later duplicate CLI options usually override earlier defaults, depending
      on the application parser.

Examples:
  ./scripts/dev/run_server.sh
  ./scripts/dev/run_server.sh --port 18080
  ./scripts/dev/run_server.sh --host 127.0.0.1 --workers 4

Options:
  -h, --help
      Show this help text and exit.
EOF
}

case "${1:-}" in
  -h|--help)
    usage
    exit 0
    ;;
esac

cd "${PROJECT_ROOT}"

is_supported_python() {
  local candidate="$1"
  if [[ -z "${candidate}" ]]; then
    return 1
  fi
  if ! command -v "${candidate}" >/dev/null 2>&1 && [[ ! -x "${candidate}" ]]; then
    return 1
  fi
  "${candidate}" -c "${PYTHON_RUNTIME_CHECK}" >/dev/null 2>&1
}

if [[ -x "${PROJECT_ROOT}/.venv/bin/python" ]]; then
  exec "${PROJECT_ROOT}/.venv/bin/python" -m src.app "${DEFAULT_ARGS[@]}" "$@"
fi

if command -v uv >/dev/null 2>&1; then
  exec uv run python -m src.app "${DEFAULT_ARGS[@]}" "$@"
fi

if is_supported_python python3; then
  exec python3 -m src.app "${DEFAULT_ARGS[@]}" "$@"
fi

if is_supported_python python; then
  exec python -m src.app "${DEFAULT_ARGS[@]}" "$@"
fi

echo "No supported Python runtime was found. Run ./scripts/dev/install_env.sh first." >&2
echo "Required: Python 3.12 or 3.13." >&2
exit 127
