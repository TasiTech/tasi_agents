#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd -P)"

usage() {
  cat <<'EOF'
Usage:
  ./scripts/release/build.sh [VERSION]
  ./scripts/release/build.sh --version VERSION [OPTIONS]

Build an offline Docker installation package. Every Linux amd64 and arm64 variant
includes the Kata installer, verified offline archive and execution images
by default. No sandbox flags are needed.

What it does:
  1. Builds the API and WebUI Docker images.
  2. Builds a unified vLLM runtime image when the selected package composition
     includes MinerU, embedding/rerank/image-embedding, ASR, or TTS local services.
  3. Saves all required images into images/tasi-agents-images.tar.
  4. Copies installer scripts, Compose files, .env*.example, and config/config.yaml.
  5. Creates dist/tasi-agents-PACKAGE_COMPOSITION-VERSION.tar.gz.

Arguments:
  VERSION
      Optional Docker image tag and package version.
      Must be a valid Docker tag, for example 1.0.0, 202606191430, dev-test.
      If omitted, the current timestamp is used.

Options:
  --version VERSION
      Same as the positional VERSION argument. Use this form in scripts when
      the version value may look like an option.

  --output-dir DIR
      Directory where the unpacked package directory and .tar.gz archive are
      written. Relative paths are resolved from the current shell.
      Default: dist under the repository root.

  --include-vm-worker
      Include x86_64 template media under guest-media/ and the standalone KVM
      service under vm-node/. Requires python3. The Web installer uses neither.

  --offline-sandbox
      Explicitly request the default Linux amd64 or arm64 kit with Kata, controller,
      worker and Ubuntu 24.04 sandbox tools.
  --include-docker-sandbox
      Same on amd64 and arm64. Other platforms include only controller and worker
      images and the standalone installer for compatibility.
      First installs authorize all signed-in users. Tool execution requires
      io.containerd.kata.v2 on the Docker host. The build cache must include
      python:3.12-slim-bookworm.
  --without-docker-sandbox
      Explicitly build the legacy VM-only package without Kata or Docker
      execution images. Use this for platforms without a bundled Kata profile.

  --kata-archive FILE
      Use a local official Kata archive. By default the verified archive is
      cached in dist/ and reused by subsequent builds.
  --sandbox-image FILE
      Include a docker save .tar, .tgz or .tar.gz. Repeat for more images.
      With no explicit image or store, bundle the Ubuntu 24.04 tools image
      for the target architecture along with compatible dist/tasi-sandbox-* archives.
      Cache the default Ubuntu archive under .tmp/release-cache/sandbox.
      Distribute it as part of the installation package.
  --sandbox-store DIR
      Read only managed archives from a TASI .sandbox-control/vm-images directory.
  --default-sandbox-image SHA256
      Archive digest to select on first install. Defaults to the first archive.
  --from-images TAG
      Repackage a trusted TASI API, WebUI, controller and worker already on
      this Docker host. The worker must support SSH. Refreshes the controller
      code from source without downloading dependencies. Reuse a cached Ubuntu
      sandbox image or archive, or provide --sandbox-image. Use a new --version.

  --platform PLATFORM
      Docker build target platform for API, WebUI, and runtime images.
      Supported aliases: arm, arm64, aarch64 -> linux/arm64;
                         x86, amd64, x86_64 -> linux/amd64.
      You may also pass a full Docker platform such as linux/arm64.
      Default: current Docker builder platform.

  --docker-build-network NETWORK
      Network mode used by Docker build RUN steps. Use host when apt/pip DNS
      works on the host but fails inside Docker build.
      Default: value of DOCKER_BUILD_NETWORK, otherwise host.

  --variant PACKAGE_COMPOSITION
      Package composition. Default: api-webui-external.

      api-webui-external
          Package API and WebUI. MinerU, embedding, rerank, ASR, and TTS
          are configured as external services.

      api-webui-mineru
          Package api, webui, and the local mineru-openai-server service.
          Embedding, rerank, ASR, and TTS remain external.

      api-webui-mineru-embedding-rerank
          Package api, webui, MinerU, and vLLM embedding/rerank/image-embedding services.
          ASR and TTS remain external.

      api-webui-mineru-embedding-rerank-asr-tts
          Package api, webui, MinerU, vLLM embedding/rerank/image-embedding, and vLLM ASR/TTS.

      Compatibility aliases are still accepted for existing automation, but
      new scripts should use the explicit service-composition names above:
        base -> api-webui-external
        mineru -> api-webui-mineru
        mineru-vllm-kb -> api-webui-mineru-embedding-rerank
        mineru-vllm-full -> api-webui-mineru-embedding-rerank-asr-tts

  -h, --help
      Show this help text and exit without building anything.

  --api-base-image IMAGE
      Base image used by docker/Dockerfile.api.
      Default: ubuntu:24.04

  --web-node-image IMAGE
      Node image used by docker/Dockerfile.webui.
      Default: node:22-alpine

  --pip-index-url URL
      Python package index used while building API and runtime images.
      Default: https://pypi.tuna.tsinghua.edu.cn/simple

  --apt-mirror URL|PRESET
      Ubuntu apt mirror used while building API and runtime images. If omitted,
      linux/arm64 builds use http://mirrors.aliyun.com/ubuntu-ports and
      linux/amd64 builds use http://mirrors.aliyun.com/ubuntu.
      Presets: aliyun, aliyun-ecs, tuna, none.
      Use aliyun-ecs on Alibaba Cloud ECS private networks.

  --vllm-base-image IMAGE
      Base image used by docker/Dockerfile.vllm-runtime.
      Default: vllm/vllm-openai:v0.21.0

  --mineru-base-image IMAGE
      Deprecated compatibility alias for --vllm-base-image.

  --mineru-model-source SOURCE
      Model download source passed to mineru-models-download during build.
      Default: modelscope

  --vllm-image IMAGE
      Unified runtime image tag saved into packages that include local MinerU
      or vLLM services. In Ascend runtime this is treated as the final custom
      deployment image tag unless --vllm-ascend-image is also set.
      Default: vllm-runtime:v0.21.0 for cuda,
               vllm-ascend-runtime:v0.23.0rc1-310p for ascend

  --vllm-runtime RUNTIME
      vLLM runtime backend. Supported values: cuda, ascend.
      Default: cuda

  --vllm-ascend-base-image IMAGE
      Existing vllm-ascend base image used by docker/Dockerfile.vllm-ascend.
      This script does not build vllm-ascend from source.
      Default: quay.io/ascend/vllm-ascend:v0.23.0rc1-310p

  --vllm-ascend-image IMAGE
      Custom Ascend vLLM deployment image tag to build and package.
      Default: vllm-ascend-runtime:v0.23.0rc1-310p

  --vllm-ascend-shm-size SIZE
      Shared memory size written into generated Ascend vLLM env examples.
      Default: 1g

  --embedding-model MODEL
      Model name written into the generated package env example for both the
      optional vLLM embedding service and API embedding client.
      Default: Qwen/Qwen3-Embedding-0.6B

  --rerank-model MODEL
      Model name written into the generated package env example for both the
      optional vLLM rerank service and API rerank client.
      Default: Qwen/Qwen3-Reranker-0.6B

      Compatibility aliases --vllm-embedding-model and --vllm-rerank-model are
      still accepted.

  --vllm-image-embedding-model MODEL
      Model name written into the generated package vLLM env example for the
      optional image embedding service used by image upload/retrieval.
      Default: Qwen/Qwen3-VL-Embedding-2B

  --image-embedding-dim DIM
      Image embedding dimension written into the generated package env example.
      Default: 2048

  --vllm-asr-model MODEL
      Model name written into the generated package vLLM env example for the
      optional vLLM ASR service.
      Default: Qwen/Qwen3-ASR-0.6B

  --vllm-tts-model MODEL
      Model name written into the generated package vLLM env example for the
      optional vLLM TTS service.
      Default: Qwen/Qwen3-TTS-12Hz-0.6B-Base

  --include-paddleocr-models
      Warm PaddleOCR/PaddleX models while building the API image, so the final
      API image carries the model cache needed for offline PaddleOCR server mode.

  --paddleocr-warmup-server-url URL
      VLM service URL used during API image build warmup. Required when
      --include-paddleocr-models is enabled unless PADDLEOCR_WARMUP_SERVER_URL
      is set in the environment.
      Default: value of PADDLEOCR_WARMUP_SERVER_URL, otherwise empty.
      Aliases: --paddleocr-vl-rec-server-url, --vl_rec_server_url

  --paddleocr-warmup-model MODEL
      Model name passed to --vl_rec_model_name during image build warmup.
      Default: PaddleOCR-VL-1.6-0.9B
      Aliases: --paddleocr-vl-rec-model-name, --vl_rec_model_name

  --paddleocr-warmup-input PATH
      Input document used for warmup. If PATH exists on the host, this script
      copies that single file into the API image for warmup. Otherwise PATH is
      treated as an image-internal path. If omitted, Dockerfile.api generates a
      small reference PDF automatically.
      Default: /tmp/paddleocr-warmup-reference.pdf

  --paddleocr-cache-home PATH
      Image-internal PaddleOCR/PaddleX cache directory used during warmup and
      written into the generated .env.example.
      Default: /root/.paddlex

Examples:
  ./scripts/release/build.sh
  ./scripts/release/build.sh 202607091430
  ./scripts/release/build.sh --variant api-webui-mineru --version 202607091430
  ./scripts/release/build.sh --platform x86 --variant api-webui-external
  ./scripts/release/build.sh --platform arm --variant api-webui-external
  ./scripts/release/build.sh --platform linux/amd64 --variant api-webui-mineru
  ./scripts/release/build.sh --platform linux/arm64 --without-docker-sandbox --variant api-webui-mineru
  ./scripts/release/build.sh --platform x86 --variant api-webui-mineru-embedding-rerank --vllm-runtime cuda --vllm-image vllm-runtime:v0.21.0
  ./scripts/release/build.sh --platform arm --without-docker-sandbox --variant api-webui-mineru-embedding-rerank-asr-tts --vllm-runtime cuda --vllm-image vllm-runtime:v0.21.0
  ./scripts/release/build.sh --platform arm --without-docker-sandbox --variant api-webui-mineru-embedding-rerank --vllm-runtime ascend --vllm-ascend-base-image quay.io/ascend/vllm-ascend:v0.23.0rc1-310p
  ./scripts/release/build.sh --platform arm --without-docker-sandbox --variant api-webui-mineru-embedding-rerank-asr-tts --vllm-runtime ascend --vllm-ascend-image vllm-ascend-runtime:v0.23.0rc1-310p
  ./scripts/release/build.sh --variant api-webui-mineru-embedding-rerank --embedding-model Qwen/Qwen3-Embedding-0.6B --rerank-model Qwen/Qwen3-Reranker-0.6B
  ./scripts/release/build.sh --variant api-webui-mineru-embedding-rerank --embedding-model /models/Qwen3-Embedding-0.6B --rerank-model /models/Qwen3-Reranker-0.6B
  ./scripts/release/build.sh --variant api-webui-mineru-embedding-rerank --vllm-image-embedding-model /models/Qwen3-VL-Embedding-2B --image-embedding-dim 2048
  ./scripts/release/build.sh --variant api-webui-mineru-embedding-rerank-asr-tts --vllm-asr-model Qwen/Qwen3-ASR-0.6B --vllm-tts-model Qwen/Qwen3-TTS-12Hz-0.6B-Base
  ./scripts/release/build.sh --include-paddleocr-models --vl_rec_server_url http://101.6.68.85:30080/paddleocr-vl/v1 --vl_rec_model_name PaddleOCR-VL-1.6-0.9B
EOF
}

normalize_package_composition() {
  case "$1" in
    api-webui-external|base)
      printf '%s\n' api-webui-external
      ;;
    api-webui-mineru|mineru)
      printf '%s\n' api-webui-mineru
      ;;
    api-webui-mineru-embedding-rerank|api-webui-mineru-vllm-embedding-rerank|mineru-vllm-kb)
      printf '%s\n' api-webui-mineru-embedding-rerank
      ;;
    api-webui-mineru-embedding-rerank-asr-tts|api-webui-mineru-vllm-embedding-rerank-asr-tts|mineru-vllm-full)
      printf '%s\n' api-webui-mineru-embedding-rerank-asr-tts
      ;;
    *)
      return 1
      ;;
  esac
}

normalize_vllm_runtime() {
  case "$1" in
    cuda|nvidia)
      printf '%s\n' cuda
      ;;
    ascend|npu)
      printf '%s\n' ascend
      ;;
    *)
      return 1
      ;;
  esac
}

normalize_platform() {
  case "$1" in
    "")
      printf '%s\n' ""
      ;;
    arm|arm64|aarch64|linux/arm64|linux/aarch64|linux/arm64/v8)
      printf '%s\n' linux/arm64
      ;;
    x86|x86_64|amd64|linux/amd64|linux/x86_64)
      printf '%s\n' linux/amd64
      ;;
    linux/*)
      printf '%s\n' "$1"
      ;;
    *)
      return 1
      ;;
  esac
}

normalize_apt_mirror() {
  local value="$1"
  local platform="$2"
  case "${value}" in
    ""|none|default)
      printf '%s\n' ""
      ;;
    aliyun)
      case "${platform}" in
        linux/arm64)
          printf '%s\n' http://mirrors.aliyun.com/ubuntu-ports
          ;;
        *)
          printf '%s\n' http://mirrors.aliyun.com/ubuntu
          ;;
      esac
      ;;
    aliyun-ecs|aliyun_vpc|aliyun-vpc)
      case "${platform}" in
        linux/arm64)
          printf '%s\n' http://mirrors.cloud.aliyuncs.com/ubuntu-ports
          ;;
        *)
          printf '%s\n' http://mirrors.cloud.aliyuncs.com/ubuntu
          ;;
      esac
      ;;
    tuna|tsinghua)
      case "${platform}" in
        linux/arm64)
          printf '%s\n' https://mirrors.tuna.tsinghua.edu.cn/ubuntu-ports
          ;;
        *)
          printf '%s\n' https://mirrors.tuna.tsinghua.edu.cn/ubuntu
          ;;
      esac
      ;;
    *)
      printf '%s\n' "${value}"
      ;;
  esac
}

VERSION=""
OUTPUT_DIR="${ROOT_DIR}/dist"
BUILD_PLATFORM=""
DOCKER_BUILD_NETWORK="${DOCKER_BUILD_NETWORK:-host}"
PACKAGE_COMPOSITION="api-webui-external"
API_BASE_IMAGE="ubuntu:24.04"
WEB_NODE_IMAGE="node:22-alpine"
APT_MIRROR_PRESET="${APT_MIRROR:-aliyun}"
APT_MIRROR=""
PIP_INDEX_URL="https://pypi.tuna.tsinghua.edu.cn/simple"
VLLM_BASE_IMAGE="vllm/vllm-openai:v0.21.0"
MINERU_MODEL_DOWNLOAD_SOURCE="modelscope"
VLLM_IMAGE="vllm-runtime:v0.21.0"
VLLM_IMAGE_WAS_SET="false"
VLLM_RUNTIME="cuda"
VLLM_ASCEND_BASE_IMAGE="quay.io/ascend/vllm-ascend:v0.23.0rc1-310p"
VLLM_ASCEND_IMAGE=""
VLLM_ASCEND_SHM_SIZE="1g"
EMBEDDING_MODEL_NAME="Qwen/Qwen3-Embedding-0.6B"
RERANK_MODEL_NAME="Qwen/Qwen3-Reranker-0.6B"
VLLM_IMAGE_EMBEDDING_MODEL="Qwen/Qwen3-VL-Embedding-2B"
IMAGE_EMBEDDING_DIM="2048"
VLLM_ASR_MODEL="Qwen/Qwen3-ASR-0.6B"
VLLM_TTS_MODEL="Qwen/Qwen3-TTS-12Hz-0.6B-Base"
INCLUDE_PADDLEOCR_MODELS="false"
INCLUDE_VM_WORKER="false"
INCLUDE_DOCKER_SANDBOX="false"
OFFLINE_SANDBOX=false
WITHOUT_DOCKER_SANDBOX=false
SANDBOX_ARGS=()
KATA_ARGS=(--archive-dir "$ROOT_DIR/dist")
SOURCE_TAG=""
PADDLEOCR_WARMUP_SERVER_URL="${PADDLEOCR_WARMUP_SERVER_URL:-}"
PADDLEOCR_WARMUP_MODEL="PaddleOCR-VL-1.6-0.9B"
PADDLEOCR_WARMUP_INPUT="/tmp/paddleocr-warmup-reference.pdf"
PADDLEOCR_CACHE_HOME="/root/.paddlex"

while [ "$#" -gt 0 ]; do
  case "$1" in
    --version)
      VERSION="${2:-}"
      shift 2
      ;;
    --output-dir)
      OUTPUT_DIR="${2:-}"
      shift 2
      ;;
    --platform)
      if ! BUILD_PLATFORM="$(normalize_platform "${2:-}")"; then
        echo "Invalid Docker build platform for --platform: ${2:-}" >&2
        echo "Supported examples: arm, arm64, x86, amd64, linux/arm64, linux/amd64." >&2
        usage >&2
        exit 1
      fi
      shift 2
      ;;
    --docker-build-network)
      DOCKER_BUILD_NETWORK="${2:-}"
      shift 2
      ;;
    --variant)
      if ! PACKAGE_COMPOSITION="$(normalize_package_composition "${2:-}")"; then
        echo "Invalid package composition for --variant: ${2:-}" >&2
        usage >&2
        exit 1
      fi
      shift 2
      ;;
    --api-base-image)
      API_BASE_IMAGE="${2:-}"
      shift 2
      ;;
    --web-node-image)
      WEB_NODE_IMAGE="${2:-}"
      shift 2
      ;;
    --pip-index-url)
      PIP_INDEX_URL="${2:-}"
      shift 2
      ;;
    --apt-mirror)
      APT_MIRROR_PRESET="${2:-}"
      shift 2
      ;;
    --vllm-base-image)
      VLLM_BASE_IMAGE="${2:-}"
      shift 2
      ;;
    --mineru-base-image)
      VLLM_BASE_IMAGE="${2:-}"
      shift 2
      ;;
    --mineru-model-source)
      MINERU_MODEL_DOWNLOAD_SOURCE="${2:-}"
      shift 2
      ;;
    --vllm-image)
      VLLM_IMAGE="${2:-}"
      VLLM_IMAGE_WAS_SET="true"
      shift 2
      ;;
    --vllm-runtime)
      if ! VLLM_RUNTIME="$(normalize_vllm_runtime "${2:-}")"; then
        echo "Invalid vLLM runtime for --vllm-runtime: ${2:-}" >&2
        usage >&2
        exit 1
      fi
      shift 2
      ;;
    --vllm-ascend-base-image)
      VLLM_ASCEND_BASE_IMAGE="${2:-}"
      shift 2
      ;;
    --vllm-ascend-image)
      VLLM_ASCEND_IMAGE="${2:-}"
      shift 2
      ;;
    --vllm-ascend-shm-size)
      VLLM_ASCEND_SHM_SIZE="${2:-}"
      shift 2
      ;;
    --embedding-model|--vllm-embedding-model)
      EMBEDDING_MODEL_NAME="${2:-}"
      shift 2
      ;;
    --rerank-model|--vllm-rerank-model)
      RERANK_MODEL_NAME="${2:-}"
      shift 2
      ;;
    --vllm-image-embedding-model)
      VLLM_IMAGE_EMBEDDING_MODEL="${2:-}"
      shift 2
      ;;
    --image-embedding-dim)
      IMAGE_EMBEDDING_DIM="${2:-}"
      shift 2
      ;;
    --vllm-asr-model)
      VLLM_ASR_MODEL="${2:-}"
      shift 2
      ;;
    --vllm-tts-model)
      VLLM_TTS_MODEL="${2:-}"
      shift 2
      ;;
    --include-paddleocr-models)
      INCLUDE_PADDLEOCR_MODELS="true"
      shift
      ;;
    --include-vm-worker)
      INCLUDE_VM_WORKER="true"
      shift
      ;;
    --include-docker-sandbox)
      INCLUDE_DOCKER_SANDBOX="true"
      shift
      ;;
    --without-docker-sandbox)
      WITHOUT_DOCKER_SANDBOX=true
      shift
      ;;
    --offline-sandbox)
      OFFLINE_SANDBOX=true
      shift
      ;;
    --kata-archive|--sandbox-image|--sandbox-store|--default-sandbox-image|--from-images)
      [[ -n "${2:-}" && "$2" != --* ]] || { echo "$1 requires a value" >&2; exit 1; }
      OFFLINE_SANDBOX=true
      case "$1" in
        --kata-archive) KATA_ARGS=(--archive "$2") ;;
        --sandbox-image) SANDBOX_ARGS+=(--image "$2") ;;
        --sandbox-store) SANDBOX_ARGS+=(--store "$2") ;;
        --default-sandbox-image) SANDBOX_ARGS+=(--default "$2") ;;
        --from-images) SOURCE_TAG="$2" ;;
      esac
      shift 2
      ;;
    --paddleocr-warmup-server-url|--paddleocr-vl-rec-server-url|--vl_rec_server_url)
      if [ -z "${2:-}" ]; then
        echo "--paddleocr-warmup-server-url requires a URL." >&2
        usage >&2
        exit 1
      fi
      PADDLEOCR_WARMUP_SERVER_URL="${2:-}"
      shift 2
      ;;
    --paddleocr-warmup-model|--paddleocr-vl-rec-model-name|--vl_rec_model_name)
      PADDLEOCR_WARMUP_MODEL="${2:-}"
      shift 2
      ;;
    --paddleocr-warmup-input)
      PADDLEOCR_WARMUP_INPUT="${2:-}"
      shift 2
      ;;
    --paddleocr-cache-home)
      PADDLEOCR_CACHE_HOME="${2:-}"
      shift 2
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    -*)
      echo "Unknown option: $1" >&2
      usage >&2
      exit 1
      ;;
    *)
      if normalized_platform="$(normalize_platform "$1")"; then
        if [ -n "${BUILD_PLATFORM}" ]; then
          echo "Unexpected argument: $1" >&2
          usage >&2
          exit 1
        fi
        BUILD_PLATFORM="${normalized_platform}"
        shift
        continue
      fi
      if [ -n "${VERSION}" ]; then
        echo "Unexpected argument: $1" >&2
        usage >&2
        exit 1
      fi
      VERSION="$1"
      shift
      ;;
  esac
done

target_platform="${BUILD_PLATFORM:-$(normalize_platform "linux/$(uname -m)")}"
if [[ "$WITHOUT_DOCKER_SANDBOX" == true ]]; then
  if [[ "$INCLUDE_DOCKER_SANDBOX" == true || "$OFFLINE_SANDBOX" == true ]]; then
    echo "--without-docker-sandbox conflicts with Docker sandbox options" >&2
    exit 1
  fi
elif [[ "$target_platform" == linux/amd64 || "$target_platform" == linux/arm64 ]]; then
  OFFLINE_SANDBOX=true
elif [[ "$INCLUDE_DOCKER_SANDBOX" != true && "$OFFLINE_SANDBOX" != true ]]; then
  echo "Bundled Kata requires linux/amd64 or linux/arm64. Use --without-docker-sandbox for a VM-only package." >&2
  exit 1
fi
if [[ "$OFFLINE_SANDBOX" == true ]]; then
  INCLUDE_DOCKER_SANDBOX=true
  BUILD_PLATFORM="$target_platform"
  [[ "$BUILD_PLATFORM" == linux/amd64 || "$BUILD_PLATFORM" == linux/arm64 ]] ||
    { echo "Bundled Kata requires linux/amd64 or linux/arm64" >&2; exit 1; }
  if [[ -n "$SOURCE_TAG" ]]; then
    [[ "$SOURCE_TAG" =~ ^[a-zA-Z0-9][a-zA-Z0-9._-]{0,100}$ && "$SOURCE_TAG" != "$VERSION" &&
       "$PACKAGE_COMPOSITION" == api-webui-external && "$INCLUDE_VM_WORKER" == false && "$INCLUDE_PADDLEOCR_MODELS" == false ]] ||
      { echo "--from-images requires a distinct source tag and the external API/WebUI profile" >&2; exit 1; }
  fi
fi
VERSION="${VERSION:-$(date +%Y%m%d%H%M)}"
if ! [[ "${VERSION}" =~ ^[A-Za-z0-9_][A-Za-z0-9_.-]{0,127}$ ]]; then
  echo "Invalid VERSION: ${VERSION}" >&2
  echo "VERSION must be a valid Docker tag, for example: 1.0.0, 202606191430, dev-test." >&2
  exit 1
fi

if [[ "$INCLUDE_DOCKER_SANDBOX" == true && ! "$VERSION" =~ ^[a-zA-Z0-9][a-zA-Z0-9._-]{0,100}$ ]]; then
  echo "Docker execution image tags must start with a letter or digit and contain at most 101 characters." >&2
  exit 1
fi

APT_MIRROR="$(normalize_apt_mirror "${APT_MIRROR_PRESET}" "${BUILD_PLATFORM}")"

DOCKER_BUILD_COMMON_ARGS=()
if [ -n "${BUILD_PLATFORM}" ]; then
  DOCKER_BUILD_COMMON_ARGS+=(--platform "${BUILD_PLATFORM}")
fi
if [ -n "${DOCKER_BUILD_NETWORK}" ]; then
  DOCKER_BUILD_COMMON_ARGS+=(--network "${DOCKER_BUILD_NETWORK}")
fi

if [ "${VLLM_RUNTIME}" = "ascend" ]; then
  if [ -z "${VLLM_ASCEND_IMAGE}" ]; then
    if [ "${VLLM_IMAGE_WAS_SET}" = "true" ]; then
      VLLM_ASCEND_IMAGE="${VLLM_IMAGE}"
    else
      VLLM_ASCEND_IMAGE="vllm-ascend-runtime:v0.23.0rc1-310p"
    fi
  fi
  VLLM_IMAGE="${VLLM_ASCEND_IMAGE}"
fi

PACKAGE_NAME="tasi-agents-${PACKAGE_COMPOSITION}-${VERSION}"
PACKAGE_DIR="${OUTPUT_DIR}/${PACKAGE_NAME}"
IMAGE_TAR="${PACKAGE_DIR}/images/tasi-agents-images.tar"

API_IMAGE="tasi-agents/api:${VERSION}"
WEBUI_IMAGE="tasi-agents/webui:${VERSION}"

retry() {
  local attempts="$1"
  shift
  local n=1
  until "$@"; do
    if [ "${n}" -ge "${attempts}" ]; then
      return 1
    fi
    echo "Command failed. Retry ${n}/${attempts} in 5 seconds: $*"
    n=$((n + 1))
    sleep 5
  done
}

cache_ubuntu_sandbox() (
  local archive="$1"
  local legacy="$ROOT_DIR/dist/${archive##*/}"
  local image="tasi-sandbox:ubuntu24.04-${BUILD_PLATFORM#linux/}"
  local standalone="tasi-sandbox:ubuntu24.04"
  local context="$ROOT_DIR/docker/ubuntu24.04"
  local temporary
  if [[ ! -e "$archive" && ! -L "$archive" && -f "$legacy" && ! -L "$legacy" ]]; then
    mkdir -p "${archive%/*}"
    mv -nT -- "$legacy" "$archive" || [[ -f "$archive" && ! -L "$archive" ]]
  fi
  if [[ -f "$archive" && ! -L "$archive" ]]; then
    echo "==> Reusing Ubuntu sandbox archive: $archive"
    return
  fi
  if [[ -e "$archive" || -L "$archive" ]]; then
    echo "Expected a regular Ubuntu sandbox archive at $archive" >&2
    return 1
  fi
  if [[ "$(docker image inspect --format '{{.Os}}/{{.Architecture}}' "$image" 2>/dev/null)" != "$BUILD_PLATFORM" ]]; then
    if [[ "$(docker image inspect --format '{{.Os}}/{{.Architecture}}' "$standalone" 2>/dev/null)" == "$BUILD_PLATFORM" ]]; then
      image="$standalone"
    elif [[ -n "$SOURCE_TAG" ]]; then
      echo "Missing cached Ubuntu sandbox for $BUILD_PLATFORM. Build the release from source or provide --sandbox-image." >&2
      return 1
    else
      echo "==> Building Ubuntu 24.04 sandbox image for $BUILD_PLATFORM"
      retry 3 docker build "${DOCKER_BUILD_COMMON_ARGS[@]}" --build-arg "APT_MIRROR=$APT_MIRROR" \
        -f "$context/Dockerfile" -t "$image" "$context" || return 1
    fi
  fi
  mkdir -p "$(dirname "$archive")"
  temporary="$(mktemp "$archive.XXXXXX")"
  trap 'rm -f -- "$temporary"' EXIT
  docker image save "$image" | gzip -1 > "$temporary"
  mv -nT -- "$temporary" "$archive"
)

resolve_host_file() {
  local candidate="$1"
  if [ -f "${candidate}" ]; then
    (cd "$(dirname "${candidate}")" && printf '%s/%s\n' "$(pwd -P)" "$(basename "${candidate}")")
    return 0
  fi
  if [ "${candidate#/}" = "${candidate}" ] && [ -f "${ROOT_DIR}/${candidate}" ]; then
    (cd "$(dirname "${ROOT_DIR}/${candidate}")" && printf '%s/%s\n' "$(pwd -P)" "$(basename "${candidate}")")
    return 0
  fi
  return 1
}

PADDLEOCR_WARMUP_CONTEXT_INPUT="scripts/release/make_paddleocr_warmup_pdf.py"
PADDLEOCR_WARMUP_CONTEXT_DIR=""
cleanup() {
  if [ -n "${PADDLEOCR_WARMUP_CONTEXT_DIR}" ]; then
    rm -rf "${PADDLEOCR_WARMUP_CONTEXT_DIR}"
  fi
}
trap cleanup EXIT

if [ "${INCLUDE_VM_WORKER}" = true ]; then
  command -v python3 >/dev/null || { echo "--include-vm-worker requires python3" >&2; exit 1; }
fi

if [[ "$OFFLINE_SANDBOX" == true ]]; then
  if ! python3 -I -B -c 'import sys; sys.exit(sys.version_info < (3, 6))' 2>/dev/null; then
    echo "Offline sandbox packaging requires Python 3.6 or later." >&2
    exit 1
  fi
  for output in "$PACKAGE_DIR" "$PACKAGE_DIR.tar.gz" "$PACKAGE_DIR.tar.gz.sha256"; do
    [[ ! -e "$output" && ! -L "$output" ]] ||
      { echo "Offline output exists: $output. Choose a fresh --version or --output-dir." >&2; exit 1; }
  done
else
  rm -rf "${PACKAGE_DIR}"
fi
mkdir -p "${PACKAGE_DIR}/images" "${PACKAGE_DIR}/config" "${PACKAGE_DIR}/data" "${PACKAGE_DIR}/log"
if [[ "$OFFLINE_SANDBOX" == true ]]; then
  echo "==> Bundling the Kata installer, verified offline archive and Docker execution images"
  bash "$ROOT_DIR/scripts/release/install_kata.sh" --stage "$PACKAGE_DIR" --platform "$BUILD_PLATFORM" "${KATA_ARGS[@]}"
  if [[ " ${SANDBOX_ARGS[*]} " != *" --image "* && " ${SANDBOX_ARGS[*]} " != *" --store "* ]]; then
    ubuntu_sandbox_archive="$ROOT_DIR/.tmp/release-cache/sandbox/tasi-sandbox-ubuntu24.04-${BUILD_PLATFORM#linux/}.tar.gz"
    cache_ubuntu_sandbox "$ubuntu_sandbox_archive"
    SANDBOX_ARGS+=(--image "$ubuntu_sandbox_archive" --discover "$ROOT_DIR/dist")
  fi
  python3 -I -B "$ROOT_DIR/scripts/release/offline_sandbox.py" stage "$PACKAGE_DIR/images/sandbox" \
    --architecture "${BUILD_PLATFORM#linux/}" "${SANDBOX_ARGS[@]}"
fi

if [ "${INCLUDE_PADDLEOCR_MODELS}" = "true" ]; then
  if PADDLEOCR_WARMUP_HOST_INPUT="$(resolve_host_file "${PADDLEOCR_WARMUP_INPUT}")"; then
    mkdir -p "${ROOT_DIR}/dist"
    PADDLEOCR_WARMUP_CONTEXT_DIR="$(mktemp -d "${ROOT_DIR}/dist/.paddleocr-warmup.XXXXXX")"
    cp "${PADDLEOCR_WARMUP_HOST_INPUT}" "${PADDLEOCR_WARMUP_CONTEXT_DIR}/input.pdf"
    case "${PADDLEOCR_WARMUP_CONTEXT_DIR}" in
      "${ROOT_DIR}"/*)
        PADDLEOCR_WARMUP_CONTEXT_INPUT="${PADDLEOCR_WARMUP_CONTEXT_DIR#${ROOT_DIR}/}/input.pdf"
        ;;
      *)
        echo "Warmup input staging directory is outside Docker build context: ${PADDLEOCR_WARMUP_CONTEXT_DIR}" >&2
        exit 1
        ;;
    esac
    PADDLEOCR_WARMUP_INPUT="/tmp/paddleocr-warmup-input.pdf"
  fi
fi

echo "==> Base images"
echo "API_BASE_IMAGE=${API_BASE_IMAGE}"
echo "WEB_NODE_IMAGE=${WEB_NODE_IMAGE}"
echo "BUILD_PLATFORM=${BUILD_PLATFORM:-default}"
echo "DOCKER_BUILD_NETWORK=${DOCKER_BUILD_NETWORK:-default}"
echo "APT_MIRROR=${APT_MIRROR:-}"
echo "PIP_INDEX_URL=${PIP_INDEX_URL}"
echo "VLLM_BASE_IMAGE=${VLLM_BASE_IMAGE}"
echo "MINERU_MODEL_DOWNLOAD_SOURCE=${MINERU_MODEL_DOWNLOAD_SOURCE}"
echo "VLLM_RUNTIME=${VLLM_RUNTIME}"
echo "VLLM_IMAGE=${VLLM_IMAGE}"
echo "VLLM_ASCEND_BASE_IMAGE=${VLLM_ASCEND_BASE_IMAGE}"
echo "VLLM_ASCEND_IMAGE=${VLLM_ASCEND_IMAGE}"
echo "VLLM_ASCEND_SHM_SIZE=${VLLM_ASCEND_SHM_SIZE}"
echo "EMBEDDING_MODEL_NAME=${EMBEDDING_MODEL_NAME}"
echo "RERANK_MODEL_NAME=${RERANK_MODEL_NAME}"
echo "VLLM_IMAGE_EMBEDDING_MODEL=${VLLM_IMAGE_EMBEDDING_MODEL}"
echo "IMAGE_EMBEDDING_DIM=${IMAGE_EMBEDDING_DIM}"
echo "VLLM_ASR_MODEL=${VLLM_ASR_MODEL}"
echo "VLLM_TTS_MODEL=${VLLM_TTS_MODEL}"
echo "INCLUDE_PADDLEOCR_MODELS=${INCLUDE_PADDLEOCR_MODELS}"
echo "PADDLEOCR_WARMUP_SERVER_URL=${PADDLEOCR_WARMUP_SERVER_URL:-}"
echo "PADDLEOCR_WARMUP_MODEL=${PADDLEOCR_WARMUP_MODEL}"
echo "PADDLEOCR_WARMUP_INPUT=${PADDLEOCR_WARMUP_INPUT}"
echo "PADDLEOCR_WARMUP_CONTEXT_INPUT=${PADDLEOCR_WARMUP_CONTEXT_INPUT}"
echo "PADDLEOCR_CACHE_HOME=${PADDLEOCR_CACHE_HOME}"
echo "PACKAGE_COMPOSITION=${PACKAGE_COMPOSITION}"

if [ "${INCLUDE_PADDLEOCR_MODELS}" = "true" ] && [ -z "${PADDLEOCR_WARMUP_SERVER_URL}" ]; then
  echo "--include-paddleocr-models requires --paddleocr-warmup-server-url URL or PADDLEOCR_WARMUP_SERVER_URL." >&2
  exit 1
fi

if [[ -n "$SOURCE_TAG" ]]; then
  IMAGES=()
  for service in api webui execution-worker execution-controller; do
    source_image="tasi-agents/$service:$SOURCE_TAG"
    target_image="tasi-agents/$service:$VERSION"
    if docker image inspect "$target_image" >/dev/null 2>&1; then
      echo "Refusing to overwrite $target_image. Choose an unused --version." >&2
      exit 1
    fi
    [[ "$(docker image inspect --format '{{.Os}}/{{.Architecture}}' "$source_image")" == "$BUILD_PLATFORM" ]] ||
      { echo "Missing or incompatible image: $source_image" >&2; exit 1; }
    if [[ "$service" == execution-worker &&
          "$(docker image inspect --format '{{index .Config.Labels "io.tasi.ssh-proxy"}}' "$source_image")" != 1 ]]; then
      echo "$source_image does not support managed SSH. Choose a newer source tag or build from source." >&2
      exit 1
    fi
  done
  for service in api webui execution-worker execution-controller; do
    source_image="tasi-agents/$service:$SOURCE_TAG"
    target_image="tasi-agents/$service:$VERSION"
    case "$service" in
      api|webui)
        context="$ROOT_DIR/scripts/release"
        if [[ "$service" == webui ]]; then context="$ROOT_DIR/docker"; fi
        docker build --platform "$BUILD_PLATFORM" --network none --pull=false --build-arg "SOURCE_IMAGE=$source_image" \
          -f "$ROOT_DIR/scripts/release/Dockerfile.offline-$service" -t "$target_image" "$context"
        ;;
      execution-controller)
        tar -C "$ROOT_DIR" --exclude=__pycache__ -cf - docker/Dockerfile.execution-controller \
          src/agent/vm src/agent/sandbox/image_archive.py |
          docker build --platform "$BUILD_PLATFORM" --network none --pull=false \
            --build-arg "CONTROLLER_BASE_IMAGE=$source_image" \
            -f docker/Dockerfile.execution-controller -t "$target_image" -
        ;;
      execution-worker) docker tag "$source_image" "$target_image" ;;
    esac
    IMAGES+=("$target_image")
  done
else
  echo "==> Building API image: ${API_IMAGE}"
  retry 3 docker build \
    "${DOCKER_BUILD_COMMON_ARGS[@]}" \
    --build-arg "API_BASE_IMAGE=${API_BASE_IMAGE}" \
    --build-arg "APT_MIRROR=${APT_MIRROR}" \
    --build-arg "PIP_INDEX_URL=${PIP_INDEX_URL}" \
    --build-arg "INCLUDE_PADDLEOCR_MODELS=${INCLUDE_PADDLEOCR_MODELS}" \
    --build-arg "PADDLEOCR_WARMUP_SERVER_URL=${PADDLEOCR_WARMUP_SERVER_URL}" \
    --build-arg "PADDLEOCR_WARMUP_MODEL=${PADDLEOCR_WARMUP_MODEL}" \
    --build-arg "PADDLEOCR_WARMUP_INPUT=${PADDLEOCR_WARMUP_INPUT}" \
    --build-arg "PADDLEOCR_WARMUP_CONTEXT_INPUT=${PADDLEOCR_WARMUP_CONTEXT_INPUT}" \
    --build-arg "PADDLEOCR_CACHE_HOME=${PADDLEOCR_CACHE_HOME}" \
    -f "${ROOT_DIR}/docker/Dockerfile.api" \
    -t "${API_IMAGE}" \
    "${ROOT_DIR}"

  echo "==> Building WebUI image: ${WEBUI_IMAGE}"
  retry 3 docker build \
    "${DOCKER_BUILD_COMMON_ARGS[@]}" \
    --build-arg "WEB_NODE_IMAGE=${WEB_NODE_IMAGE}" \
    -f "${ROOT_DIR}/docker/Dockerfile.webui" \
    -t "${WEBUI_IMAGE}" \
    "${ROOT_DIR}"

  IMAGES=("${API_IMAGE}" "${WEBUI_IMAGE}")

  if [ "$INCLUDE_DOCKER_SANDBOX" = true ]; then
    EXECUTION_DEPS_IMAGE="tasi-agents/execution-deps:${VERSION}"
    WORKER_IMAGE="tasi-agents/execution-worker:${VERSION}"
    CONTROLLER_IMAGE="tasi-agents/execution-controller:${VERSION}"
    EXECUTION_BUILD_ARGS=(--network none --pull=false)
    if [ -n "$BUILD_PLATFORM" ]; then
      EXECUTION_BUILD_ARGS+=(--platform "$BUILD_PLATFORM")
    fi
    echo "==> Building Docker execution images for ${VERSION}"
    # A fresh build of the complete package needs apt for LibreOffice in
    # the dependency stage. Keep the worker and controller builds offline.
    deps_args=("${EXECUTION_BUILD_ARGS[@]}")
    if [[ "$OFFLINE_SANDBOX" == true ]]; then deps_args=("${DOCKER_BUILD_COMMON_ARGS[@]}"); fi
    retry 3 docker build "${deps_args[@]}" --build-arg "API_IMAGE=$API_IMAGE" \
      -f "$ROOT_DIR/docker/Dockerfile.execution-deps" -t "$EXECUTION_DEPS_IMAGE" "$ROOT_DIR"
    retry 3 docker build "${EXECUTION_BUILD_ARGS[@]}" --build-arg "DEPS_IMAGE=$EXECUTION_DEPS_IMAGE" \
      -f "$ROOT_DIR/docker/Dockerfile.execution-worker" -t "$WORKER_IMAGE" "$ROOT_DIR"
    retry 3 docker build "${EXECUTION_BUILD_ARGS[@]}" \
      -f "$ROOT_DIR/docker/Dockerfile.execution-controller" -t "$CONTROLLER_IMAGE" "$ROOT_DIR"
    IMAGES+=("$WORKER_IMAGE" "$CONTROLLER_IMAGE")
  fi
fi

case "${PACKAGE_COMPOSITION}" in
  api-webui-mineru|api-webui-mineru-embedding-rerank|api-webui-mineru-embedding-rerank-asr-tts)
    if [ "${VLLM_RUNTIME}" = "ascend" ]; then
      echo "==> Building Ascend vLLM runtime image: ${VLLM_IMAGE}"
      retry 3 docker build \
        "${DOCKER_BUILD_COMMON_ARGS[@]}" \
        --build-arg "VLLM_ASCEND_BASE_IMAGE=${VLLM_ASCEND_BASE_IMAGE}" \
        --build-arg "APT_MIRROR=${APT_MIRROR}" \
        --build-arg "PIP_INDEX_URL=${PIP_INDEX_URL}" \
        --build-arg "MINERU_MODEL_DOWNLOAD_SOURCE=${MINERU_MODEL_DOWNLOAD_SOURCE}" \
        -f "${ROOT_DIR}/docker/Dockerfile.vllm-ascend" \
        -t "${VLLM_IMAGE}" \
        "${ROOT_DIR}"
    else
      echo "==> Building vLLM runtime image: ${VLLM_IMAGE}"
      retry 3 docker build \
        "${DOCKER_BUILD_COMMON_ARGS[@]}" \
        --build-arg "VLLM_BASE_IMAGE=${VLLM_BASE_IMAGE}" \
        --build-arg "APT_MIRROR=${APT_MIRROR}" \
        --build-arg "PIP_INDEX_URL=${PIP_INDEX_URL}" \
        --build-arg "MINERU_MODEL_DOWNLOAD_SOURCE=${MINERU_MODEL_DOWNLOAD_SOURCE}" \
        -f "${ROOT_DIR}/docker/Dockerfile.vllm-runtime" \
        -t "${VLLM_IMAGE}" \
        "${ROOT_DIR}"
    fi
    IMAGES+=("${VLLM_IMAGE}")
    ;;
esac

echo "==> Saving images"
docker save "${IMAGES[@]}" -o "${IMAGE_TAR}"
printf '%s\n' "${IMAGES[@]}" > "${PACKAGE_DIR}/images/tasi-agents-images.list"

if [ "${INCLUDE_VM_WORKER}" = true ]; then
  GUEST_IMAGE="tasi-agent-runtime:${VERSION}"
  GUEST_DIR="${PACKAGE_DIR}/guest-media"
  python3 -I "${ROOT_DIR}/scripts/vm/prepare_guest.py" bundle --output "${GUEST_DIR}"
  echo "==> Building separate VM guest image: ${GUEST_IMAGE}"
  # The Q35/KVM guest is always x86_64, even for an ARM Web API build.
  GUEST_BUILD_ARGS=(--platform linux/amd64)
  if [ -n "${DOCKER_BUILD_NETWORK}" ]; then
    GUEST_BUILD_ARGS+=(--network "${DOCKER_BUILD_NETWORK}")
  fi
  retry 3 docker build "${GUEST_BUILD_ARGS[@]}" \
    -f "${ROOT_DIR}/docker/Dockerfile.vm-worker" -t "${GUEST_IMAGE}" "${ROOT_DIR}"
  docker save "${GUEST_IMAGE}" -o "${GUEST_DIR}/runtime.tar"
  (cd "${GUEST_DIR}" && sha256sum guest.py skill_mount.py prepare_guest.py tasi-vm-guest.service runtime.tar > SHA256SUMS)

  # The node only needs the stdlib transport, scheduler and libvirt backend.
  # Do not ship Web application modules, local configuration or certificates.
  NODE_DIR="${PACKAGE_DIR}/vm-node"
  NODE_FILES=(src/agent/vm/{__init__,node,server,wire,hypervisor,resources}.py
              scripts/vm/{node.example.json,tasi-vm-node.service})
  mkdir -p "${NODE_DIR}/src/agent/vm" "${NODE_DIR}/scripts/vm"
  for node_file in "${NODE_FILES[@]}"; do
    cp "${ROOT_DIR}/${node_file}" "${NODE_DIR}/${node_file}"
  done
  (cd "${NODE_DIR}" && sha256sum "${NODE_FILES[@]}" > SHA256SUMS)
fi

echo "==> Copying installer files"
cp "${ROOT_DIR}/docker/docker-compose.package.yml" "${PACKAGE_DIR}/docker-compose.yml"
cp "${ROOT_DIR}/docker/docker-compose.onlyoffice.yml" "${PACKAGE_DIR}/docker-compose.onlyoffice.yml"
cp "${ROOT_DIR}/docker/docker-compose.package.webui-tls.yml" "${PACKAGE_DIR}/docker-compose.webui-tls.yml"
cp "${ROOT_DIR}/docker/docker-compose.sandbox.yml" "${PACKAGE_DIR}/docker-compose.sandbox.yml"
cp "${ROOT_DIR}/scripts/release/docker-compose.vm.yml" "${PACKAGE_DIR}/docker-compose.vm.yml"
mkdir -p "${PACKAGE_DIR}/docs" "${PACKAGE_DIR}/scripts/vm"
cp "${ROOT_DIR}"/docs/{vm_release,vm_guest,vm_node,vm_packages,onlyoffice}.md "${PACKAGE_DIR}/docs/"
if [ "$INCLUDE_DOCKER_SANDBOX" = true ]; then
  cp "$ROOT_DIR/docs/docker_execution.md" "$PACKAGE_DIR/docs/"
  cp "$ROOT_DIR/scripts/release/"{start_execution_controller,install_kata}.sh "$PACKAGE_DIR/"
  chmod 0755 "$PACKAGE_DIR/start_execution_controller.sh" "$PACKAGE_DIR/install_kata.sh"
fi
cp "${ROOT_DIR}/scripts/vm/README.md" "${PACKAGE_DIR}/scripts/vm/"
case "${PACKAGE_COMPOSITION}" in
  api-webui-mineru|api-webui-mineru-embedding-rerank|api-webui-mineru-embedding-rerank-asr-tts)
    cp "${ROOT_DIR}/docker/docker-compose.package.mineru.yml" "${PACKAGE_DIR}/docker-compose.mineru.cuda.yml"
    cp "${ROOT_DIR}/docker/docker-compose.package.mineru-ascend.yml" "${PACKAGE_DIR}/docker-compose.mineru.ascend.yml"
    if [ "${VLLM_RUNTIME}" = "ascend" ]; then
      cp "${ROOT_DIR}/docker/docker-compose.package.mineru-ascend.yml" "${PACKAGE_DIR}/docker-compose.mineru.yml"
    else
      cp "${ROOT_DIR}/docker/docker-compose.package.mineru.yml" "${PACKAGE_DIR}/docker-compose.mineru.yml"
    fi
    ;;
esac
case "${PACKAGE_COMPOSITION}" in
  api-webui-mineru-embedding-rerank|api-webui-mineru-embedding-rerank-asr-tts)
    cp "${ROOT_DIR}/docker/docker-compose.package.vllm-kb.yml" "${PACKAGE_DIR}/docker-compose.vllm-kb.cuda.yml"
    cp "${ROOT_DIR}/docker/docker-compose.package.vllm-ascend-kb.yml" "${PACKAGE_DIR}/docker-compose.vllm-kb.ascend.yml"
    if [ "${VLLM_RUNTIME}" = "ascend" ]; then
      cp "${ROOT_DIR}/docker/docker-compose.package.vllm-ascend-kb.yml" "${PACKAGE_DIR}/docker-compose.vllm-kb.yml"
    else
      cp "${ROOT_DIR}/docker/docker-compose.package.vllm-kb.yml" "${PACKAGE_DIR}/docker-compose.vllm-kb.yml"
    fi
    ;;
esac
case "${PACKAGE_COMPOSITION}" in
  api-webui-mineru-embedding-rerank-asr-tts)
    cp "${ROOT_DIR}/docker/docker-compose.package.vllm-audio.yml" "${PACKAGE_DIR}/docker-compose.vllm-audio.cuda.yml"
    cp "${ROOT_DIR}/docker/docker-compose.package.vllm-ascend-audio.yml" "${PACKAGE_DIR}/docker-compose.vllm-audio.ascend.yml"
    if [ "${VLLM_RUNTIME}" = "ascend" ]; then
      cp "${ROOT_DIR}/docker/docker-compose.package.vllm-ascend-audio.yml" "${PACKAGE_DIR}/docker-compose.vllm-audio.yml"
    else
      cp "${ROOT_DIR}/docker/docker-compose.package.vllm-audio.yml" "${PACKAGE_DIR}/docker-compose.vllm-audio.yml"
    fi
    ;;
esac
cp "${ROOT_DIR}/scripts/release/install.sh" "${PACKAGE_DIR}/install.sh"
cp "${ROOT_DIR}/scripts/release/startup.sh" "${PACKAGE_DIR}/startup.sh"
cp "${ROOT_DIR}/src/common/startup_settings.py" "${PACKAGE_DIR}/startup_settings.py"
cp "${ROOT_DIR}/scripts/release/shutdown.sh" "${PACKAGE_DIR}/shutdown.sh"
cp "${ROOT_DIR}/scripts/release/uninstall.sh" "${PACKAGE_DIR}/uninstall.sh"
cp "${ROOT_DIR}/scripts/release/package_docker.sh" "${PACKAGE_DIR}/package_docker.sh"
if [[ "$OFFLINE_SANDBOX" == true ]]; then
  cp "$ROOT_DIR/scripts/release/offline_sandbox.py" "$PACKAGE_DIR/"
  cp "$ROOT_DIR/scripts/release/offline.yaml" "$PACKAGE_DIR/config/config.yaml"
  cp "$ROOT_DIR/docs/offline_sandbox.md" "$PACKAGE_DIR/README.md"
  cat > "$PACKAGE_DIR/.env.example" <<'EOF'
API_PORT=10706
WEBUI_PORT=8501
TASI_ALLOW_REGISTRATION=false
WORKSPACE_BASE_PATH=/app/workspace
# Optional initial administrator settings. A blank password generates one at install time.
# DEFAULT_ADMIN_USERNAME=admin
# DEFAULT_ADMIN_PASSWORD=
# DEFAULT_ADMIN_PHONE=
EOF
else
  cp "${ROOT_DIR}/.env.example" "${PACKAGE_DIR}/.env.example"
  # Source development uses a loopback default. The release chooses its bind at startup.
  sed -i '/^[[:space:]]*WEBUI_BIND_HOST[[:space:]]*=/d' "${PACKAGE_DIR}/.env.example"
  cp "${ROOT_DIR}/config/config.yaml" "${PACKAGE_DIR}/config/config.yaml"
fi
cat > "${PACKAGE_DIR}/package.env" <<EOF
APP_VERSION=${VERSION}
PACKAGE_VARIANT=${PACKAGE_COMPOSITION}
PACKAGE_WEBUI_BIND_HOST=0.0.0.0
VLLM_RUNTIME=${VLLM_RUNTIME}
DOCKER_SANDBOX_INCLUDED=${INCLUDE_DOCKER_SANDBOX}
OFFLINE_SANDBOX_INCLUDED=${OFFLINE_SANDBOX}
EOF
case "${PACKAGE_COMPOSITION}" in
  api-webui-mineru|api-webui-mineru-embedding-rerank|api-webui-mineru-embedding-rerank-asr-tts)
    cp "${ROOT_DIR}/.env.mineru.example" "${PACKAGE_DIR}/.env.mineru.example"
    ;;
esac
case "${PACKAGE_COMPOSITION}" in
  api-webui-mineru-embedding-rerank|api-webui-mineru-embedding-rerank-asr-tts)
    cp "${ROOT_DIR}/.env.vllm-kb.example" "${PACKAGE_DIR}/.env.vllm-kb.example"
    ;;
esac
case "${PACKAGE_COMPOSITION}" in
  api-webui-mineru-embedding-rerank-asr-tts)
    cp "${ROOT_DIR}/.env.vllm-audio.example" "${PACKAGE_DIR}/.env.vllm-audio.example"
    ;;
esac
chmod +x "${PACKAGE_DIR}/install.sh"
chmod +x "${PACKAGE_DIR}/startup.sh"
chmod +x "${PACKAGE_DIR}/shutdown.sh"
chmod +x "${PACKAGE_DIR}/uninstall.sh"
chmod +x "${PACKAGE_DIR}/package_docker.sh"

set_env_file_value() {
  local file="$1"
  local key="$2"
  local value="$3"
  if grep -q -E "^${key}=" "${file}"; then
    sed -i.bak "s|^${key}=.*|${key}=${value}|" "${file}"
    rm -f "${file}.bak"
  else
    printf '%s=%s\n' "${key}" "${value}" >> "${file}"
  fi
}

# Development settings on the build machine must never become release defaults.
if [ "$INCLUDE_DOCKER_SANDBOX" = true ]; then
  set_env_file_value "$PACKAGE_DIR/.env.example" TASI_REQUIRE_VM false
  set_env_file_value "$PACKAGE_DIR/.env.example" TASI_EXECUTION_BACKEND docker
  set_env_file_value "$PACKAGE_DIR/.env.example" TASI_DOCKER_USERS '*'
else
  set_env_file_value "$PACKAGE_DIR/.env.example" TASI_REQUIRE_VM true
fi
set_env_file_value "${PACKAGE_DIR}/.env.example" TASI_ALLOW_LOCAL_EXECUTION false
set_env_file_value "${PACKAGE_DIR}/.env.example" SANDBOX_DOCKER_ENABLED false

echo "PADDLEOCR_MODELS_INCLUDED=${INCLUDE_PADDLEOCR_MODELS}" >> "${PACKAGE_DIR}/package.env"
if [ "${INCLUDE_PADDLEOCR_MODELS}" = "true" ]; then
  echo "PADDLEOCR_CACHE_HOME=${PADDLEOCR_CACHE_HOME}" >> "${PACKAGE_DIR}/package.env"
  set_env_file_value "${PACKAGE_DIR}/.env.example" PADDLEOCR_CACHE_HOME "${PADDLEOCR_CACHE_HOME}"
  set_env_file_value "${PACKAGE_DIR}/.env.example" PADDLE_PDX_CACHE_HOME "${PADDLEOCR_CACHE_HOME}"
fi

set_mineru_env_example_value() {
  set_env_file_value "${PACKAGE_DIR}/.env.mineru.example" "$@"
}

set_vllm_kb_env_example_value() {
  set_env_file_value "${PACKAGE_DIR}/.env.vllm-kb.example" "$@"
}

set_vllm_audio_env_example_value() {
  set_env_file_value "${PACKAGE_DIR}/.env.vllm-audio.example" "$@"
}

case "${PACKAGE_COMPOSITION}" in
  api-webui-mineru|api-webui-mineru-embedding-rerank|api-webui-mineru-embedding-rerank-asr-tts)
    set_mineru_env_example_value MINERU_BACKEND vlm-http-client
    set_mineru_env_example_value MINERU_SERVER_URL http://mineru-openai-server:30000
    set_mineru_env_example_value VLLM_RUNTIME "${VLLM_RUNTIME}"
    set_mineru_env_example_value VLLM_IMAGE "${VLLM_IMAGE}"
    set_mineru_env_example_value VLLM_ASCEND_SHM_SIZE "${VLLM_ASCEND_SHM_SIZE}"
    ;;
esac
case "${PACKAGE_COMPOSITION}" in
  api-webui-mineru-embedding-rerank|api-webui-mineru-embedding-rerank-asr-tts)
    set_vllm_kb_env_example_value VLLM_RUNTIME "${VLLM_RUNTIME}"
    set_vllm_kb_env_example_value VLLM_IMAGE "${VLLM_IMAGE}"
    set_vllm_kb_env_example_value VLLM_ASCEND_SHM_SIZE "${VLLM_ASCEND_SHM_SIZE}"
    set_vllm_kb_env_example_value EMBEDDING_MODEL_NAME "${EMBEDDING_MODEL_NAME}"
    set_vllm_kb_env_example_value EMBEDDING_BASE_URL http://vllm-embedding:8000/v1
    set_vllm_kb_env_example_value EMBEDDING_PARAMS '{"batch_size":50,"timeout":60}'
    set_vllm_kb_env_example_value RERANK_MODEL_NAME "${RERANK_MODEL_NAME}"
    set_vllm_kb_env_example_value RERANK_BASE_URL http://vllm-rerank:8000/v1
    set_vllm_kb_env_example_value RERANK_PARAMS '{"timeout":60}'
    set_vllm_kb_env_example_value VLLM_IMAGE_EMBEDDING_MODEL "${VLLM_IMAGE_EMBEDDING_MODEL}"
    set_vllm_kb_env_example_value IMAGE_MODEL_NAME "${VLLM_IMAGE_EMBEDDING_MODEL}"
    set_vllm_kb_env_example_value IMAGE_ENDPOINT http://vllm-image-embedding:8000/v2/embed
    set_vllm_kb_env_example_value IMAGE_PARAMS "{\"api_format\":\"vllm_v2_embed\",\"embedding_dim\":${IMAGE_EMBEDDING_DIM},\"timeout\":60}"
    set_vllm_kb_env_example_value IMAGE_EMBEDDING_DIM "${IMAGE_EMBEDDING_DIM}"
    set_vllm_kb_env_example_value DOCUMENT_INDEX_IMAGES true
    ;;
esac
case "${PACKAGE_COMPOSITION}" in
  api-webui-mineru-embedding-rerank-asr-tts)
    set_vllm_audio_env_example_value VLLM_RUNTIME "${VLLM_RUNTIME}"
    set_vllm_audio_env_example_value VLLM_IMAGE "${VLLM_IMAGE}"
    set_vllm_audio_env_example_value VLLM_ASCEND_SHM_SIZE "${VLLM_ASCEND_SHM_SIZE}"
    set_vllm_audio_env_example_value VLLM_ASR_MODEL "${VLLM_ASR_MODEL}"
    set_vllm_audio_env_example_value ASR_TYPE openai-asr
    set_vllm_audio_env_example_value ASR_BASE_URL http://vllm-asr:8000/v1/audio/transcriptions
    set_vllm_audio_env_example_value ASR_MODEL "${VLLM_ASR_MODEL}"
    set_vllm_audio_env_example_value VLLM_TTS_MODEL "${VLLM_TTS_MODEL}"
    set_vllm_audio_env_example_value TTS_TYPE openai-tts
    set_vllm_audio_env_example_value TTS_BASE_URL http://vllm-tts:8000/v1/audio/speech
    set_vllm_audio_env_example_value TTS_MODEL "${VLLM_TTS_MODEL}"
    ;;
esac
rm -f "${PACKAGE_DIR}"/.env*.example.bak

echo "==> Creating archive"
mkdir -p "${OUTPUT_DIR}"
if [[ "$OFFLINE_SANDBOX" == true ]]; then
  (
    cd "$PACKAGE_DIR"
    kata=(kata-go-static-*-"${BUILD_PLATFORM#linux/}".tar.zst)
    [[ ${#kata[@]} == 1 && -s "${kata[0]}" && -x install_kata.sh && -s images/sandbox/manifest.json ]] ||
      { echo "Missing or ambiguous Kata installation media" >&2; exit 1; }
    sha256sum images/tasi-agents-images.tar images/tasi-agents-images.list images/sandbox/* "${kata[0]}" \
      install_kata.sh offline_sandbox.py start_execution_controller.sh > SHA256SUMS
  )
fi
tar -C "${OUTPUT_DIR}" -cf - "${PACKAGE_NAME}" | gzip -1 > "${OUTPUT_DIR}/${PACKAGE_NAME}.tar.gz"
(cd "$OUTPUT_DIR" && sha256sum "${PACKAGE_NAME}.tar.gz" > "${PACKAGE_NAME}.tar.gz.sha256")

echo
echo "Package created: ${OUTPUT_DIR}/${PACKAGE_NAME}.tar.gz"
echo "Install on target host:"
echo "  tar -xzf ${PACKAGE_NAME}.tar.gz"
echo "  cd ${PACKAGE_NAME}"
if [[ "$OFFLINE_SANDBOX" == true ]]; then
  echo "  sudo bash ./install.sh  # Select HTTP or HTTPS"
else
  echo "  ./install.sh"
fi
if [[ "$INCLUDE_DOCKER_SANDBOX" == true && "$OFFLINE_SANDBOX" != true ]]; then
  echo "On a dedicated Docker host without Kata, install the TASI profile once"
  echo "  sudo bash ./install_kata.sh --tasi-profile --restart-controller"
  echo "For an existing Kata installation, check compatibility first"
  echo "  sudo bash ./install_kata.sh --check"
fi
