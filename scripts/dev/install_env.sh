#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd -- "${SCRIPT_DIR}/../.." && pwd)"
VENV_DIR="${PROJECT_ROOT}/.venv"
PYTHON_RUNTIME_CHECK='import sys; raise SystemExit(0 if (3, 12) <= sys.version_info[:2] < (3, 14) else 1)'
PYTHON_RUNTIME_LABEL='Python 3.12 or 3.13'
UV_INSTALLER_URL='https://astral.sh/uv/install.sh'
source "$SCRIPT_DIR/execution.sh"

usage() {
  cat <<'EOF'
Usage:
  ./scripts/dev/install_env.sh --sandbox docker|kata

Install the source runtime environment:
  - create or reuse .venv
  - install backend Python dependencies from requirements.txt
  - install frontend dependencies under src/webui
  - prepare the selected Docker runtime and build TASI execution images

Options:
  --sandbox docker|kata
      Select Docker runc or Kata. Subsequent installs and starts reuse this choice.

  -h, --help
      Show this help text and exit.

Details:
  Python
      The script looks for Python 3.13/3.12 first, then validates python3/python.
      If no working Python 3.12 or 3.13 is found, it tries to install one
      with a supported system package manager, then falls back to uv.
      It creates .venv under the repository root when .venv does not exist.

  Backend dependencies
      Installed with .venv/bin/python -m pip install -r requirements.txt.

  Frontend dependencies
      Installed with npm install --prefix src/webui.

Requirements:
  - Python 3.12 or 3.13
  - Node.js LTS with npm

Examples:
  ./scripts/dev/install_env.sh --sandbox docker
  ./scripts/dev/install_env.sh --sandbox kata
EOF
}

if [[ "${1:-}" == "-h" || "${1:-}" == "--help" ]]; then
  usage
  exit 0
fi
dev_execution_args "$@"
if (( ${#DEV_APP_ARGS[@]} )); then
  echo "Unexpected argument: ${DEV_APP_ARGS[0]}" >&2
  usage >&2
  exit 1
fi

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

find_supported_python() {
  local candidate
  for candidate in python3.13 python3.12 python3 python; do
    if is_supported_python "${candidate}"; then
      command -v "${candidate}"
      return
    fi
  done

  local uv_exe
  uv_exe="$(find_uv)"
  if [[ -n "${uv_exe}" ]]; then
    for candidate in 3.13 3.12; do
      local uv_python
      uv_python="$("${uv_exe}" python find "${candidate}" 2>/dev/null || true)"
      if is_supported_python "${uv_python}"; then
        printf '%s\n' "${uv_python}"
        return
      fi
    done
  fi

  return 1
}

run_with_sudo_if_needed() {
  if [[ "$(id -u)" -eq 0 ]]; then
    "$@"
    return
  fi
  if command -v sudo >/dev/null 2>&1; then
    sudo "$@"
    return
  fi
  echo "This install step requires root privileges, but sudo was not found: $*" >&2
  return 1
}

try_install_packages() {
  local manager="$1"
  shift
  echo "==> Installing $* with ${manager}"
  run_with_sudo_if_needed "${manager}" install -y "$@"
}

print_python_install_failure() {
  local manager="$1"
  cat >&2 <<EOF
Could not install a supported Python runtime with ${manager}.
Your enabled repositories do not appear to provide Python 3.12 or 3.13 packages.

Install ${PYTHON_RUNTIME_LABEL}, then rerun this script. Common options:
  - enable your distro's extra repositories for Python 3.12/3.13 packages
  - install uv manually, then run: uv python install 3.12
  - build/install Python 3.12 or 3.13 and ensure python3.12/python3.13 is on PATH
EOF
}

refresh_uv_path() {
  local candidate
  for candidate in "${HOME:-}/.local/bin" "${HOME:-}/.cargo/bin"; do
    if [[ -n "${candidate}" && -d "${candidate}" && ":${PATH}:" != *":${candidate}:"* ]]; then
      export PATH="${candidate}:${PATH}"
    fi
  done
  hash -r 2>/dev/null || true
}

find_uv() {
  refresh_uv_path
  command -v uv 2>/dev/null || true
}

try_install_download_tool() {
  if command -v curl >/dev/null 2>&1 || command -v wget >/dev/null 2>&1; then
    return 0
  fi

  if command -v apt-get >/dev/null 2>&1; then
    try_install_packages apt-get curl || try_install_packages apt-get wget
    return
  fi
  if command -v dnf >/dev/null 2>&1; then
    try_install_packages dnf curl || try_install_packages dnf wget
    return
  fi
  if command -v yum >/dev/null 2>&1; then
    try_install_packages yum curl || try_install_packages yum wget
    return
  fi
  return 1
}

try_install_uv_from_package_manager() {
  if command -v apt-get >/dev/null 2>&1; then
    try_install_packages apt-get uv && return
  fi
  if command -v dnf >/dev/null 2>&1; then
    try_install_packages dnf uv && return
  fi
  if command -v yum >/dev/null 2>&1; then
    try_install_packages yum uv && return
  fi
  if command -v brew >/dev/null 2>&1; then
    brew install uv && return
  fi
  return 1
}

try_install_uv_from_installer() {
  try_install_download_tool || return 1

  echo "==> Installing uv with standalone installer"
  if command -v curl >/dev/null 2>&1; then
    curl -LsSf "${UV_INSTALLER_URL}" | sh
  elif command -v wget >/dev/null 2>&1; then
    wget -qO- "${UV_INSTALLER_URL}" | sh
  else
    return 1
  fi
  refresh_uv_path
  [[ -n "$(find_uv)" ]]
}

install_uv() {
  local uv_exe
  uv_exe="$(find_uv)"
  if [[ -n "${uv_exe}" ]]; then
    return 0
  fi

  echo "==> uv was not found; installing uv"
  if try_install_uv_from_package_manager || try_install_uv_from_installer; then
    uv_exe="$(find_uv)"
    if [[ -n "${uv_exe}" ]]; then
      return 0
    fi
  fi

  echo "uv could not be installed automatically. Install uv manually, then rerun this script." >&2
  return 1
}

try_install_python_with_uv() {
  local uv_exe
  if ! install_uv; then
    echo "==> uv fallback is unavailable; cannot install Python with uv"
    return 1
  fi
  uv_exe="$(find_uv)"
  if [[ -z "${uv_exe}" ]]; then
    echo "==> uv was installed or requested, but uv is still not on PATH"
    return 1
  fi

  echo "==> Installing Python 3.12 with uv"
  "${uv_exe}" python install 3.12
}

try_install_default_python_if_supported() {
  local manager="$1"
  try_install_packages "${manager}" python3 python3-devel || return 1
  if find_supported_python >/dev/null; then
    return 0
  fi

  echo "==> System python3 is not ${PYTHON_RUNTIME_LABEL}; falling back to uv"
  return 1
}

install_supported_python() {
  if command -v apt-get >/dev/null 2>&1; then
    echo "==> Installing ${PYTHON_RUNTIME_LABEL} with apt-get"
    run_with_sudo_if_needed apt-get update
    if try_install_packages apt-get python3.13 python3.13-venv python3.13-dev; then return; fi
    if try_install_packages apt-get python3.12 python3.12-venv python3.12-dev; then return; fi
    if try_install_python_with_uv; then return; fi
    print_python_install_failure apt-get
    exit 127
  fi

  if command -v dnf >/dev/null 2>&1; then
    echo "==> Installing ${PYTHON_RUNTIME_LABEL} with dnf"
    if try_install_packages dnf python3.13 python3.13-devel; then return; fi
    if try_install_packages dnf python3.12 python3.12-devel; then return; fi
    if try_install_default_python_if_supported dnf; then return; fi
    if try_install_python_with_uv; then return; fi
    print_python_install_failure dnf
    exit 127
  fi

  if command -v yum >/dev/null 2>&1; then
    echo "==> Installing ${PYTHON_RUNTIME_LABEL} with yum"
    if try_install_packages yum python3.13 python3.13-devel; then return; fi
    if try_install_packages yum python3.12 python3.12-devel; then return; fi
    if try_install_default_python_if_supported yum; then return; fi
    if try_install_python_with_uv; then return; fi
    print_python_install_failure yum
    exit 127
  fi

  if command -v brew >/dev/null 2>&1; then
    echo "==> Installing ${PYTHON_RUNTIME_LABEL} with Homebrew"
    if brew install python@3.13; then return; fi
    if brew install python@3.12; then return; fi
    if try_install_python_with_uv; then return; fi
    print_python_install_failure brew
    exit 127
  fi

  if try_install_python_with_uv; then return; fi

  echo "${PYTHON_RUNTIME_LABEL} is required but was not found, and no supported installer was found." >&2
  echo "Install ${PYTHON_RUNTIME_LABEL}, then rerun this script." >&2
  exit 127
}

find_npm() {
  command -v npm 2>/dev/null || true
}

install_node_lts() {
  if command -v apt-get >/dev/null 2>&1; then
    echo "==> Installing Node.js and npm with apt-get"
    run_with_sudo_if_needed apt-get update
    run_with_sudo_if_needed apt-get install -y nodejs npm
    return
  fi

  if command -v dnf >/dev/null 2>&1; then
    echo "==> Installing Node.js and npm with dnf"
    run_with_sudo_if_needed dnf install -y nodejs npm
    return
  fi

  if command -v yum >/dev/null 2>&1; then
    echo "==> Installing Node.js and npm with yum"
    run_with_sudo_if_needed yum install -y nodejs npm
    return
  fi

  if command -v brew >/dev/null 2>&1; then
    echo "==> Installing Node.js LTS with Homebrew"
    brew install node@22 || brew install node
    return
  fi

  echo "npm is required for the WebUI but was not found, and no supported installer was found." >&2
  echo "Install Node.js LTS, then rerun this script." >&2
  exit 127
}

resolve_npm() {
  local npm_exe
  npm_exe="$(find_npm)"
  if [[ -z "${npm_exe}" ]]; then
    install_node_lts >&2
    npm_exe="$(find_npm)"
  fi

  if [[ -z "${npm_exe}" ]]; then
    echo "Node.js was installed or requested, but npm was not found. Open a new terminal, then rerun this script." >&2
    exit 127
  fi

  printf '%s\n' "${npm_exe}"
}

resolve_python() {
  local python_exe
  python_exe="$(find_supported_python || true)"
  if [[ -z "${python_exe}" ]]; then
    install_supported_python >&2
    python_exe="$(find_supported_python || true)"
  fi

  if [[ -z "${python_exe}" ]]; then
    echo "${PYTHON_RUNTIME_LABEL} was installed or requested, but no working executable was found." >&2
    exit 127
  fi

  printf '%s\n' "${python_exe}"
}

prepare_docker_engine() {
  dev_use_local_docker
  if [[ ! -x /usr/bin/docker ]]; then
    if command -v apt-get >/dev/null 2>&1; then
      run_with_sudo_if_needed apt-get update
      try_install_packages apt-get docker.io
    else
      echo "Install Docker Engine for this Linux distribution, then rerun the installer." >&2
      return 1
    fi
  fi
  if [[ ! -S /var/run/docker.sock ]]; then
    if [[ -d /run/systemd/system ]]; then
      run_with_sudo_if_needed systemctl start docker
    else
      run_with_sudo_if_needed service docker start
    fi
  fi
  dev_check_docker
}

prepare_kata_runtime() {
  local installer="$PROJECT_ROOT/scripts/release/install_kata.sh"
  if [[ -x /opt/kata/bin/kata-runtime ]]; then
    bash "$installer" --check
    return
  fi
  local cache="$DEV_INSTALL_DIR/kata-cache" stage archive
  mkdir -p -- "$cache"
  stage="$(mktemp -d "$DEV_INSTALL_DIR/kata-stage.XXXXXX")"
  bash "$installer" --stage "$stage" --archive-dir "$cache"
  for archive in "$stage"/kata-go-static-*.tar.zst; do
    run_with_sudo_if_needed bash "$installer" --tasi-profile --archive "$archive"
    rm -f -- "$archive"
  done
  rmdir -- "$stage"
}

prepare_docker_engine
if [[ "$DEV_SANDBOX" == kata ]]; then prepare_kata_runtime; fi

PYTHON_EXE="$(resolve_python)"

if [[ ! -x "${VENV_DIR}/bin/python" ]]; then
  echo "==> Creating ${PYTHON_RUNTIME_LABEL} virtual environment"
  "${PYTHON_EXE}" -m venv "${VENV_DIR}"
fi

if [[ -x "${VENV_DIR}/bin/python" ]]; then
  VENV_PYTHON="${VENV_DIR}/bin/python"
else
  echo "Virtual environment Python was not found after creating .venv." >&2
  exit 1
fi

if ! "${VENV_PYTHON}" -c "${PYTHON_RUNTIME_CHECK}" >/dev/null 2>&1; then
  echo ".venv must use ${PYTHON_RUNTIME_LABEL}. Remove .venv and rerun this script." >&2
  exit 1
fi

echo "==> Installing backend dependencies"
"${VENV_PYTHON}" -m pip install --upgrade pip
"${VENV_PYTHON}" -m pip install -r "${PROJECT_ROOT}/requirements.txt"

NPM_EXE="$(resolve_npm)"

echo "==> Installing frontend dependencies"
"${NPM_EXE}" install --include=optional --prefix "${PROJECT_ROOT}/src/webui"

echo "==> Building development execution images"
dev_build_execution_images "$VENV_PYTHON"
mkdir -p -- "$DEV_INSTALL_DIR"
runtime_file="$(mktemp "$DEV_INSTALL_DIR/runtime.XXXXXX")"
printf '%s\n' "$DEV_SANDBOX" > "$runtime_file"
mv -fT -- "$runtime_file" "$DEV_INSTALL_DIR/runtime"

echo
echo "Source environment and $DEV_SANDBOX execution images installed."
echo "Backend: ./scripts/dev/run_server.sh"
echo "WebUI:   ./scripts/dev/run_webui.sh"
