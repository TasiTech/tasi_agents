#!/usr/bin/env bash
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "${SCRIPT_DIR}/../.." && pwd)"

usage() {
  cat <<'EOF'
Usage:
  ./scripts/dev/run_webui.sh [NPM_DEV_ARG...]

Start the React/TypeScript WebUI development server.

What it does:
  cd src/webui
  npm run dev -- [NPM_DEV_ARG...]

Arguments:
  NPM_DEV_ARG
      Extra arguments passed after `npm run dev --`.
      Use this for Vite flags such as --host, --port, or --strictPort.

Examples:
  ./scripts/dev/run_webui.sh
  ./scripts/dev/run_webui.sh --host 127.0.0.1
  ./scripts/dev/run_webui.sh --port 8501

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

cd "${PROJECT_ROOT}/src/webui"
npm run dev -- "$@"
