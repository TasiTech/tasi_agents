#!/usr/bin/env bash
# Shared setup for the developer launchers. The release controller owns Docker.

dev_execution_args() {
  local selected="${TASI_DOCKER_RUNTIME:-}"
  local explicit=false
  DEV_APP_ARGS=()
  while [[ "$#" -gt 0 ]]; do
    case "$1" in
      --sandbox)
        if [[ "$#" -lt 2 ]]; then printf '%s\n' '--sandbox requires docker or kata.' >&2; return 2; fi
        selected="$2"
        explicit=true
        shift 2
        ;;
      --sandbox=*) selected="${1#--sandbox=}"; explicit=true; shift ;;
      *) DEV_APP_ARGS+=("$1"); shift ;;
    esac
  done
  DEV_INSTALL_DIR="$PROJECT_ROOT/.tmp/dev-execution"
  if [[ "$explicit" == false && -z "$selected" && -f "$DEV_INSTALL_DIR/runtime" ]]; then
    read -r selected < "$DEV_INSTALL_DIR/runtime"
  fi
  case "$selected" in
    docker|kata) DEV_SANDBOX="$selected" ;;
    "")
      echo "Choose --sandbox docker (runc) or --sandbox kata when installing the development environment." >&2
      return 2
      ;;
    *) echo "--sandbox requires docker or kata." >&2; return 2 ;;
  esac
  if [[ "$(uname -s)" != Linux ]]; then
    echo "The development execution controller requires Linux or WSL." >&2
    return 1
  fi
  local digest
  digest="$(printf '%s\n' "$PROJECT_ROOT" "$EUID" | sha256sum)"
  DEV_IMAGE_TAG="dev-${digest:0:16}"
  digest="$(printf '%s\n' "$DEV_IMAGE_TAG" "$DEV_SANDBOX" | sha256sum)"
  DEV_DEPLOYMENT="${digest:0:16}"
}

dev_use_local_docker() {
  unset DOCKER_CONTEXT
  export DOCKER_HOST=unix:///var/run/docker.sock
}

dev_check_docker() {
  if [[ ! -x /usr/bin/docker || ! -S /var/run/docker.sock ]] || ! docker info >/dev/null; then
    echo "A running local Docker Engine and access to /var/run/docker.sock are required." >&2
    return 1
  fi
}

dev_build_execution_images() {
  local python="$1"
  local base="${TASI_DEV_PYTHON_IMAGE:-python:3.12-slim-bookworm}"
  local deps="tasi-agents/execution-deps:$DEV_IMAGE_TAG"
  local source="$base" install=true cached="tasi-agents/dev-worker-dependency-source:$DEV_IMAGE_TAG"
  if [[ "$base" == python:3.12-slim-bookworm ]] &&
      "$python" "$SCRIPT_DIR/build_worker_dependency_source.py" "$cached" "$base"; then
    source="$cached"
    install=false
  fi
  docker build --pull=false --network host --build-arg "API_IMAGE=$source" \
    --build-arg http_proxy --build-arg https_proxy --build-arg no_proxy \
    --build-arg HTTP_PROXY --build-arg HTTPS_PROXY --build-arg NO_PROXY \
    --build-arg "EXECUTION_PYTHON_IMAGE=$base" --build-arg "INSTALL_DEV_WORKER_DEPS=$install" \
    -f "$PROJECT_ROOT/docker/Dockerfile.execution-deps" -t "$deps" "$PROJECT_ROOT"
  docker build --pull=false --network none --build-arg "DEPS_IMAGE=$deps" \
    --build-arg "EXECUTION_PYTHON_IMAGE=$base" \
    -f "$PROJECT_ROOT/docker/Dockerfile.execution-worker" -t "tasi-agents/execution-worker:$DEV_IMAGE_TAG" "$PROJECT_ROOT"
  docker build --pull=false --network none --build-arg "CONTROLLER_BASE_IMAGE=$base" \
    -f "$PROJECT_ROOT/docker/Dockerfile.execution-controller" -t "tasi-agents/execution-controller:$DEV_IMAGE_TAG" "$PROJECT_ROOT"
}

dev_start_controller() {
  local runtime_root="/tmp/tasi-dev-$EUID"
  if [[ ! -d "$runtime_root" ]]; then mkdir -m 0700 -- "$runtime_root"; fi
  if [[ -L "$runtime_root" || "$(stat -c '%u:%a' -- "$runtime_root")" != "$EUID:700" ]]; then
    echo "The development runtime directory must be private and owned by the API user." >&2
    return 1
  fi
  local socket_dir="$(realpath -- "$runtime_root")/$DEV_DEPLOYMENT"
  if [[ ! -d "$socket_dir" ]]; then
    (umask 077; mkdir -p -- "$socket_dir")
  fi
  export TASI_DEV_EXECUTION_SOCKET_DIR="$socket_dir"
  export TASI_DOCKER_RUNTIME="$DEV_SANDBOX"
  bash "$PROJECT_ROOT/scripts/release/start_execution_controller.sh" "$DEV_IMAGE_TAG" "$DEV_DEPLOYMENT" --scoped
  export TASI_EXECUTION_BACKEND=docker TASI_REQUIRE_VM=false TASI_ALLOW_LOCAL_EXECUTION=false
  export SANDBOX_DOCKER_ENABLED=false
  # Empty variables prevent a legacy .env entry from re-enabling node routing.
  export TASI_VM_HOST= TASI_VM_PORT= TASI_VM_USERS= TASI_VM_CA= TASI_VM_CERT= TASI_VM_KEY=
}
