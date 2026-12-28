#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")"

. ./package_docker.sh

usage() {
  cat <<'EOF'
Usage:
  ./uninstall.sh [--type containers|images|all]

Remove resources belonging to this TASI Agents deployment.

Options:
  --type containers   Remove service containers, execution controllers, sandbox
                      containers and deployment Docker networks. Keep images.
  --type images       Remove unused package and managed sandbox images. Keep
                      containers and their networks.
  --type all          Clean containers first, then unused images (default).
  -h, --help          Show this help text.

An image used by any running or stopped container is kept. All modes keep
config/, workspace/, data/, log/, installation media and Docker data volumes.

Examples:
  ./uninstall.sh --type containers
  ./uninstall.sh --type images
  ./uninstall.sh --type all
EOF
}

cleanup_type=all
while [[ $# -gt 0 ]]; do
  case "$1" in
    -h|--help)
      usage
      exit 0
      ;;
    --type)
      if [[ $# -lt 2 || "$2" == -* ]]; then
        echo "--type requires containers, images or all." >&2
        usage >&2
        exit 1
      fi
      cleanup_type="$2"
      shift
      ;;
    --type=*)
      cleanup_type="${1#*=}"
      ;;
    *)
      echo "Unexpected argument: $1" >&2
      usage >&2
      exit 1
      ;;
  esac
  shift
done

case "$cleanup_type" in
  containers|images|all) ;;
  *)
    echo "Invalid cleanup type: $cleanup_type. Use containers, images or all." >&2
    usage >&2
    exit 1
    ;;
esac

remove_application_leftovers() {
  local project containers container name network networks
  project="$(package_project_name)"
  containers="$(docker ps -a --no-trunc --filter "name=$project-" --format '{{.ID}} {{.Names}}')"
  while read -r container name; do
    case "$name" in
      "$project"-api|"$project"-webui|"$project"-webui-loopback|"$project"-mineru-openai-server|\
      "$project"-vllm-embedding|"$project"-vllm-rerank|"$project"-vllm-image-embedding|\
      "$project"-vllm-asr|"$project"-vllm-tts)
        [[ "$container" =~ ^[a-f0-9]{64}$ ]] || return 1
        docker rm -f "$container" >/dev/null
        ;;
    esac
  done <<< "$containers"
  containers="$(docker ps -aq --filter "label=com.docker.compose.project=$project")"
  if [[ -n "$containers" ]]; then
    echo "Some Compose containers could not be removed for $project." >&2
    return 1
  fi
  network="$(package_network_name)"
  networks="$(docker network ls --filter "name=$network" --format '{{.Name}}')"
  if grep -Fxq -- "$network" <<< "$networks"; then
    docker network rm "$network" >/dev/null
  fi
}

remove_sandbox_containers() {
  local deployment="$1" controllers workers links container link
  controllers="$(docker ps -aq --no-trunc --filter "label=io.tasi.execution=$deployment")"
  while IFS= read -r container; do
    [[ -n "$container" ]] || continue
    [[ "$container" =~ ^[a-f0-9]{64}$ ]] || return 1
    docker stop --time 60 "$container" >/dev/null
    docker rm "$container" >/dev/null
  done <<< "$controllers"

  workers="$(docker ps -aq --no-trunc --filter "label=io.tasi.worker.deployment=$deployment")"
  while IFS= read -r container; do
    [[ -n "$container" ]] || continue
    [[ "$container" =~ ^[a-f0-9]{64}$ ]] || return 1
    docker rm -f "$container" >/dev/null
    links="$(docker ps -aq --no-trunc --filter "label=io.tasi.egress=$container")"
    while IFS= read -r link; do
      [[ -n "$link" ]] || continue
      [[ "$link" =~ ^[a-f0-9]{64}$ ]] || return 1
      docker rm -f "$link" >/dev/null
    done <<< "$links"
  done <<< "$workers"
}

remove_sandbox_network() {
  local deployment="$1" name network
  name="tasi-execution-egress-$deployment"
  network="$(docker network ls --no-trunc --quiet --filter "name=^${name}$" --filter "label=io.tasi.execution=$deployment")"
  [[ -n "$network" ]] || return 0
  [[ "$network" =~ ^[a-f0-9]{64}$ ]] || return 1
  docker network rm "$network" >/dev/null
}

remove_unused_images() {
  local image identity consumers failed=0
  for image in "$@"; do
    [[ "$image" =~ ^[a-zA-Z0-9][a-zA-Z0-9._:/-]*:[a-zA-Z0-9_][a-zA-Z0-9_.-]*$ ]] ||
      { echo "Invalid package image reference: $image" >&2; return 1; }
    identity="$(docker image ls --quiet --no-trunc "$image")"
    [[ -n "$identity" ]] || continue
    [[ "$identity" =~ ^sha256:[a-f0-9]{64}$ ]] || return 1
    consumers="$(docker ps -aq --filter "ancestor=$identity")"
    if [[ -n "$consumers" ]]; then
      echo "Keeping image still used by a container: $image"
      continue
    fi
    if ! docker image rm --no-prune "$image"; then
      failed=1
    fi
  done
  return "$failed"
}

[[ -f package.env ]] || { echo "Run uninstall.sh from an extracted TASI Agents package." >&2; exit 1; }
load_package_env active

if [[ "$cleanup_type" != containers ]]; then
  version="$(env_value APP_VERSION "")"
  [[ "$version" =~ ^[a-zA-Z0-9_][a-zA-Z0-9_.-]*$ ]] || { echo "Invalid package image version." >&2; exit 1; }
  images=()
  if [[ -f images/tasi-agents-images.list ]]; then
    mapfile -t images < images/tasi-agents-images.list
  else
    # Older packages have no inventory. Only their exact versioned images are known.
    images=("tasi-agents/api:$version" "tasi-agents/webui:$version")
    if [[ "${DOCKER_SANDBOX_INCLUDED:-false}" == true ]]; then
      images+=("tasi-agents/execution-worker:$version" "tasi-agents/execution-controller:$version")
    fi
  fi
fi

deployments=()
if [[ "${DOCKER_SANDBOX_INCLUDED:-false}" == true && ( -e .execution-deployment-id || -L .execution-deployment-id ) ]]; then
  deployment="$(execution_deployment_id)"
  deployments=("$deployment" "$(runc_execution_deployment_id "$deployment")")
fi

if [[ "$cleanup_type" != images ]]; then
  if [[ ${#deployments[@]} -gt 0 ]]; then
    TASI_EXECUTION_BACKEND=docker compose_or_docker_down
    remove_application_leftovers
  elif [[ -f .env ]] && ! packaged_execution_controller; then
    compose_or_docker_down
    remove_application_leftovers
  fi
  for deployment in "${deployments[@]}"; do
    remove_sandbox_containers "$deployment"
    remove_sandbox_network "$deployment"
  done
fi

if [[ "$cleanup_type" != containers ]]; then
  managed_images=()
  for deployment in "${deployments[@]}"; do
    for kind in saved worker base; do
      repository="tasi-sandbox-$kind-$deployment"
      owned="$(docker image ls --filter "reference=$repository:*" --format '{{.Repository}}:{{.Tag}}')"
      while IFS= read -r image; do
        if [[ "$image" == "$repository:"* ]]; then
          managed_images+=("$image")
        fi
      done <<< "$owned"
    done
  done
  remove_unused_images "${managed_images[@]}" "${images[@]}"
fi

echo "Completed TASI Agents cleanup ($cleanup_type). Configuration, workspace, logs and data volumes were kept."
