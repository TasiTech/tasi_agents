#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd -- "${SCRIPT_DIR}/../.." && pwd)"
DEFAULT_ARGS=(--host 127.0.0.1 --port 10706 --workers 1)
PYTHON_RUNTIME_CHECK='import sys; raise SystemExit(0 if (3, 12) <= sys.version_info[:2] < (3, 14) else 1)'
source "$SCRIPT_DIR/execution.sh"

usage() {
  cat <<'EOF'
Usage:
  ./scripts/dev/run_server.sh [--sandbox docker|kata] [APP_ARG...]

Start the TASI execution controller, then the development API/WebSocket service.
Use the mode from install_env.sh unless --sandbox explicitly selects the other runtime.

Default app arguments:
  --host 127.0.0.1
  --port 10706
  --workers 1
  --reload except on WSL Windows-mounted workspaces, where it is opt-in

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
dev_execution_args "$@"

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

if is_supported_python "${PROJECT_ROOT}/.venv/bin/python"; then
  python_cmd=("${PROJECT_ROOT}/.venv/bin/python")
elif command -v uv >/dev/null 2>&1; then
  python_cmd=(uv run python)
elif is_supported_python python3; then
  python_cmd=(python3)
elif is_supported_python python; then
  python_cmd=(python)
else
  echo "Python 3.12 or 3.13 is required. Run ./scripts/dev/install_env.sh first." >&2
  exit 127
fi
dev_use_local_docker
dev_check_docker
if ! docker image inspect "tasi-agents/execution-controller:$DEV_IMAGE_TAG" "tasi-agents/execution-worker:$DEV_IMAGE_TAG" >/dev/null 2>&1; then
  echo "Execution images are missing. Run ./scripts/dev/install_env.sh --sandbox $DEV_SANDBOX." >&2
  exit 1
fi
dev_start_controller
if [[ -f workspace/.tasi-startup.json ]]; then
  startup_values="$("${python_cmd[@]}" src/common/startup_settings.py dev)"
  while IFS='=' read -r key value; do
    case "$key" in
      API_PORT) DEFAULT_ARGS+=(--port "$value"); export TASI_INTERNAL_API_PORT="$value" ;;
      API_BIND_HOST) DEFAULT_ARGS+=(--host "$value") ;;
    esac
  done <<< "$startup_values"
fi
if [[ -z "${WSL_DISTRO_NAME:-${WSL_INTEROP:-}}" || ! "$PROJECT_ROOT" =~ ^/mnt/[a-zA-Z]/ ]]; then
  DEFAULT_ARGS+=(--reload)
fi
export TASI_DEV_OAUTH_PORT="${TASI_DEV_OAUTH_PORT:-${WEBUI_PORT:-5173}}"
export TASI_MCP_OAUTH_MANAGED_KEY="${TASI_MCP_OAUTH_MANAGED_KEY:-true}"
exec "${python_cmd[@]}" -m src.app "${DEFAULT_ARGS[@]}" "${DEV_APP_ARGS[@]}"
