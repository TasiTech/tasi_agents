#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")"

. ./package_docker.sh

usage() {
  cat <<'EOF'
Usage:
  ./shutdown.sh [--vllm-runtime cuda|ascend] [SERVICE_OR_GROUP...]

Stop running containers without removing them.

If no service is provided, the script stops every service included in the
package profile recorded by package.env.
Stopping the API also stops this package's bundled Docker controller.

Services and groups:
  all       all services included in this package profile
  api       backend API/WebSocket service
  webui     React WebUI service
  mineru    mineru-openai-server
  kb        vllm-embedding, vllm-rerank, and vllm-image-embedding
  audio     vllm-asr and vllm-tts

Examples:
  ./shutdown.sh
  ./shutdown.sh webui
  ./shutdown.sh kb audio

Options:
  --vllm-runtime RUNTIME
      Override the vLLM runtime backend used by local service Compose overlays.
      Supported values: cuda, ascend.

  -h, --help   Show this help text.
EOF
}

SERVICE_ARGS=()
VLLM_RUNTIME_OVERRIDE=""

while [ "$#" -gt 0 ]; do
  case "$1" in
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
if [ -n "${VLLM_RUNTIME_OVERRIDE}" ]; then
  export VLLM_RUNTIME="${VLLM_RUNTIME_OVERRIDE}"
fi

compose_or_docker_stop "${SERVICE_ARGS[@]}"
