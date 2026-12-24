#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")"

. ./package_docker.sh

usage() {
  cat <<'EOF'
Usage:
  ./startup.sh [OPTIONS] [SERVICE_OR_GROUP...]

Start services from an installed offline package.

If no service is provided, the script starts every service included in the
package profile recorded by package.env.

Packages built with --include-docker-sandbox start and check the bundled
controller before the API. Tools stay paused until the selected sandbox passes
preflight. Preserve .execution-deployment-id on upgrades.
Startup does not install Kata or restart Docker. On a dedicated Docker host
without Kata, the administrator can set the default Kata profile at install time
  sudo bash ./install_kata.sh --tasi-profile --restart-controller
This only restarts a paused, idle controller after checks pass.
For an existing Kata installation, check compatibility first
  sudo bash ./install_kata.sh --check
Use TASI_DOCKER_USERS in .env to restrict users or clear the initial '*' grant.
The --docker-sandbox flag below is for local development only.

Services and groups:
  all       all services included in this package profile
  api       backend API/WebSocket service
  webui     React WebUI service; also starts api
  mineru    mineru-openai-server
  kb        vllm-embedding, vllm-rerank, and vllm-image-embedding
  audio     vllm-asr and vllm-tts

Examples:
  ./startup.sh
  ./startup.sh api webui
  ./startup.sh --host 0.0.0.0 --tls-cert /path/to/fullchain.pem --tls-key /path/to/privkey.pem --allow-registration webui
  ./startup.sh mineru kb

Options:
  --host ADDRESS
      Bind the WebUI host port to this address. Defaults to 0.0.0.0.
  --tls-cert FILE --tls-key FILE
      Serve HTTPS on the WebUI port using the PEM certificate chain and private key.
  --allow-registration
      Enable registration for phone numbers an administrator has allowed.
  --sandbox kata|docker
      Select and save the packaged runtime. Kata is the default. End active
      tasks and use shutdown.sh before switching an existing deployment.
  --docker-sandbox
      Allow a local development API to use the Docker engine. Requires --local-dev
      or both local development environment settings.
  --local-dev
      Explicitly permit local execution, only on 127.0.0.1. Never use in production.
  --vm-sandbox
      Enforce per-user VMs. No node means tool-free chat only.
  --vm-ca FILE --vm-cert FILE --vm-key FILE [--vm-host NAME] [--vm-port PORT] [--vm-users IDS]
      Mount the mTLS files. Omit the host and users to configure them later
      in the deployment environment. See docs/vm_release.md.
  --vllm-runtime RUNTIME
      Override the vLLM runtime backend used by local vLLM services.
      Supported values: cuda, ascend.

  -h, --help   Show this help text.
EOF
}

SERVICE_ARGS=()
VLLM_RUNTIME_OVERRIDE=""

while [ "$#" -gt 0 ]; do
  case "$1" in
    --host|--tls-cert|--tls-key)
      set_webui_startup_option "$1" "${2:-}"
      shift
      ;;
    --allow-registration)
      export TASI_ALLOW_REGISTRATION=true
      ;;
    --docker-sandbox)
      export SANDBOX_DOCKER_ENABLED=true
      ;;
    --sandbox)
      set_sandbox_option "${2:-}"
      shift
      ;;
    --vm-sandbox|--local-dev)
      set_execution_option "$1"
      ;;
    --vm-host|--vm-port|--vm-users|--vm-ca|--vm-cert|--vm-key)
      set_vm_startup_option "$1" "${2:-}"
      shift
      ;;
    --vllm-runtime)
      case "${2:-}" in
        cuda|nvidia)
          VLLM_RUNTIME_OVERRIDE="cuda"
          ;;
        ascend|npu)
          VLLM_RUNTIME_OVERRIDE="ascend"
          ;;
        *)
          echo "Invalid vLLM runtime for --vllm-runtime: ${2:-}" >&2
          usage >&2
          exit 1
          ;;
      esac
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    --)
      shift
      SERVICE_ARGS+=("$@")
      break
      ;;
    -*)
      echo "Unknown option: $1" >&2
      usage >&2
      exit 1
      ;;
    *)
      SERVICE_ARGS+=("$1")
      ;;
  esac
  shift
done

if [ ! -f ".env" ]; then
  cp .env.example .env
  echo "Created .env from .env.example."
fi

if [ -n "${VLLM_RUNTIME_OVERRIDE}" ]; then
  export VLLM_RUNTIME="${VLLM_RUNTIME_OVERRIDE}"
fi

sync_env_defaults
prepare_vm_client
if [ -n "${VLLM_RUNTIME_OVERRIDE}" ]; then
  export VLLM_RUNTIME="${VLLM_RUNTIME_OVERRIDE}"
fi

if [ "${#SERVICE_ARGS[@]}" -eq 0 ]; then
  mapfile -t DEFAULT_SERVICES <<< "$(package_default_services)"
  SERVICE_ARGS=("${DEFAULT_SERVICES[@]}")
fi

compose_or_docker_up "${SERVICE_ARGS[@]}"
