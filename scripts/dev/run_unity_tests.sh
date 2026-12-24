#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd -- "${SCRIPT_DIR}/../.." && pwd)"

usage() {
  cat <<'EOF'
Usage:
  ./scripts/dev/run_unity_tests.sh [TEST_RUNNER_ARG...]

Run the generated unit-test helper.

What it does:
  python tools/generated_tests/run_unity_tests.py [TEST_RUNNER_ARG...]

Python resolution order:
  1. .venv/bin/python under the repository root
  2. python3
  3. python

Common arguments:
  --regen
      Regenerate generated tests before running them.

  --clean
      Clean stale generated test outputs before regeneration.

  --pytest-args=ARGS
      Pass ARGS through to pytest, for example --pytest-args=-q.

Examples:
  ./scripts/dev/run_unity_tests.sh
  ./scripts/dev/run_unity_tests.sh --regen --clean --pytest-args=-q

Options:
  -h, --help
      Show this wrapper help and exit. To see runner-specific help, run:
        python tools/generated_tests/run_unity_tests.py --help
EOF
}

case "${1:-}" in
  -h|--help)
    usage
    exit 0
    ;;
esac

resolve_python() {
  if [[ -x "${PROJECT_ROOT}/.venv/bin/python" ]]; then
    echo "${PROJECT_ROOT}/.venv/bin/python"
    return
  fi

  if command -v python3 >/dev/null 2>&1; then
    command -v python3
    return
  fi
  if command -v python >/dev/null 2>&1; then
    command -v python
    return
  fi

  echo "Linux python executable not found (.venv/bin/python or python3/python)." >&2
  exit 127
}

PYTHON_EXE="$(resolve_python)"
exec "${PYTHON_EXE}" "${PROJECT_ROOT}/tools/generated_tests/run_unity_tests.py" "$@"
