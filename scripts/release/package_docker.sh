#!/usr/bin/env bash

package_docker_usage() {
  cat <<'EOF'
Usage:
  ./package_docker.sh

This file is a helper library for the offline package scripts.
It is normally sourced by:
  ./install.sh
  ./startup.sh
  ./shutdown.sh
  ./uninstall.sh

It provides:
  - Docker Compose detection with docker-compose fallback.
  - Native docker CLI fallback for hosts where Compose is missing or broken.
  - Service and group expansion for api, webui, mineru, kb, and audio.
  - Package-composition-aware Compose overlay selection through package.env.
  - .env and optional service .env reading helpers.

User-facing entry points:
  ./install.sh [--skip-image-load] [SERVICE_OR_GROUP...]
  ./startup.sh [SERVICE_OR_GROUP...]
  ./shutdown.sh [SERVICE_OR_GROUP...]
  ./uninstall.sh

Environment keys read by this helper:
  COMPOSE_PROJECT_NAME
      Docker Compose project name. Default: tasi-agents

  package.env / PACKAGE_VARIANT
      api-webui-external, api-webui-mineru,
      api-webui-mineru-embedding-rerank, or
      api-webui-mineru-embedding-rerank-asr-tts.
      Legacy aliases base, mineru, mineru-vllm-kb, mineru-vllm-full, and the
      previous api-webui-mineru-vllm-* names are still accepted for existing
      automation.

  package.env / APP_VERSION
      Image tag for tasi-agents/api and tasi-agents/webui.

  package.env / VLLM_RUNTIME
      vLLM runtime backend for local vLLM services. Supported values: cuda,
      ascend. Default: cuda.

  VLLM_IMAGE
      Unified runtime image for local MinerU, embedding/rerank/image-embedding, and ASR/TTS
      services. Defaults to vllm-runtime:v0.21.0 for cuda and
      vllm-ascend-runtime:v0.23.0rc1-310p for ascend.

  API_PORT, WEBUI_PORT
      Host ports used by api and webui.

  API_BIND_HOST, WEBUI_BIND_HOST, WEBUI_TLS_CERT, WEBUI_TLS_KEY
      Host bind addresses (default 0.0.0.0) and optional WebUI TLS files.

  package.env / PACKAGE_WEBUI_BIND_HOST
      Deployment WebUI address, initialized by the build. An explicit --host
      or exported WEBUI_BIND_HOST takes precedence. Local development uses
      the loopback address.

  TASI_ALLOW_REGISTRATION
      Enable registration for administrator-approved phone numbers.

  TASI_EXECUTION_BACKEND=docker, TASI_DOCKER_USERS
      Use the supervised Docker execution service. --sandbox kata selects
      Kata (default). --sandbox docker explicitly selects the runc runtime.
      Set TASI_REQUIRE_VM, TASI_ALLOW_LOCAL_EXECUTION and
      SANDBOX_DOCKER_ENABLED to false and leave VM settings empty.
      Set comma-separated IDs, '*' for all signed-in users, or an empty value
      to deny tool execution. Packages built with --include-docker-sandbox
      start the controller and initially grant '*'. Other packages grant none.

  TASI_DEPLOYMENT_ID
      Optional 16-digit lowercase hexadecimal ID for the bundled controller.
      On first use the installer generates and saves .execution-deployment-id.

  TASI_ONLINE_EXCLUDE
      Persist the sandbox egress exclusions in the deployment's package.env.
      An explicitly exported value takes precedence. An empty value keeps
      the network proxy disabled.
      Keep this file with .env when moving to another package directory.

  TASI_REQUIRE_VM, TASI_VM_USERS, TASI_VM_HOST, TASI_VM_PORT
      Require per-user VMs by default. No node means tool-free chat only.
  TASI_ALLOW_LOCAL_EXECUTION
      Development only. Both TASI_REQUIRE_VM=false and TASI_ALLOW_LOCAL_EXECUTION=true
      are required, with the WebUI bound to 127.0.0.1.

  TASI_VM_CA, TASI_VM_CERT, TASI_VM_KEY
      Mount all three TLS files together. The node address and tool users
      may be set later in the deployment environment. See docs/vm_release.md.

  Optional local service settings
      .env.mineru, .env.vllm-kb, and .env.vllm-audio are read when the package
      profile includes those services.
EOF
}

compose() {
  if docker compose version >/dev/null 2>&1; then
    docker compose "$@"
    return
  fi

  if command -v docker-compose >/dev/null 2>&1; then
    docker-compose "$@"
    return
  fi

  return 127
}

PACKAGE_ENV_LOADED=false
env_value() {
  local key="$1"
  local fallback="$2"
  local value="${!key:-}"
  if [ -n "${value}" ]; then
    printf '%s' "${value}"
    return
  fi
  # Once all env files have been loaded, use the validated in-process values.
  # Never restore an explicitly empty setting from a lower priority env file.
  if [ "$PACKAGE_ENV_LOADED" = true ]; then
    printf '%s' "$fallback"
    return
  fi

  local file
  for file in package.env .env .env.mineru .env.vllm-kb .env.vllm-audio; do
    [ -f "${file}" ] || continue
    value="$(grep -E "^${key}=" "${file}" 2>/dev/null | tail -n 1 | cut -d= -f2- || true)"
    value="${value%\"}"
    value="${value#\"}"
    value="${value%\'}"
    value="${value#\'}"
    if [ -n "${value}" ]; then
      printf '%s' "${value}"
      return
    fi
  done

  printf '%s' "${fallback}"
}

trim_value() {
  local value="$1"
  value="${value#"${value%%[![:space:]]*}"}"
  value="${value%"${value##*[![:space:]]}"}"
  printf '%s' "${value}"
}

docker_env_file_args() {
  DOCKER_ENV_FILE_ARGS=()
  local file
  for file in .env .env.mineru .env.vllm-kb .env.vllm-audio package.env; do
    if [ -f "${file}" ]; then
      DOCKER_ENV_FILE_ARGS+=(--env-file "${file}")
    fi
  done
}

package_variant() {
  local profile
  profile="$(env_value PACKAGE_VARIANT api-webui-external)"
  case "${profile}" in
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
      printf '%s\n' "${profile}"
      ;;
  esac
}

variant_has_mineru() {
  case "$(package_variant)" in
    api-webui-mineru|api-webui-mineru-embedding-rerank|api-webui-mineru-embedding-rerank-asr-tts)
      return 0
      ;;
    *)
      return 1
      ;;
  esac
}

variant_has_vllm_kb() {
  case "$(package_variant)" in
    api-webui-mineru-embedding-rerank|api-webui-mineru-embedding-rerank-asr-tts)
      return 0
      ;;
    *)
      return 1
      ;;
  esac
}

variant_has_vllm_audio() {
  case "$(package_variant)" in
    api-webui-mineru-embedding-rerank-asr-tts)
      return 0
      ;;
    *)
      return 1
      ;;
  esac
}

compose_file_args() {
  local runtime
  runtime="$(vllm_runtime)"
  COMPOSE_FILE_ARGS=(-f docker-compose.yml)
  if variant_has_mineru; then
    if [ -f "docker-compose.mineru.${runtime}.yml" ]; then
      COMPOSE_FILE_ARGS+=(-f "docker-compose.mineru.${runtime}.yml")
    else
      COMPOSE_FILE_ARGS+=(-f docker-compose.mineru.yml)
    fi
  fi
  if variant_has_vllm_kb; then
    if [ -f "docker-compose.vllm-kb.${runtime}.yml" ]; then
      COMPOSE_FILE_ARGS+=(-f "docker-compose.vllm-kb.${runtime}.yml")
    else
      COMPOSE_FILE_ARGS+=(-f docker-compose.vllm-kb.yml)
    fi
  fi
  if variant_has_vllm_audio; then
    if [ -f "docker-compose.vllm-audio.${runtime}.yml" ]; then
      COMPOSE_FILE_ARGS+=(-f "docker-compose.vllm-audio.${runtime}.yml")
    else
      COMPOSE_FILE_ARGS+=(-f docker-compose.vllm-audio.yml)
    fi
  fi
}

example_env_target() {
  case "$1" in
    .env.example)
      printf '%s\n' .env
      ;;
    .env.mineru.example)
      printf '%s\n' .env.mineru
      ;;
    .env.vllm-kb.example)
      printf '%s\n' .env.vllm-kb
      ;;
    .env.vllm-audio.example)
      printf '%s\n' .env.vllm-audio
      ;;
  esac
}

package_env_example_files() {
  printf '%s\n' .env.example
  if variant_has_mineru; then
    printf '%s\n' .env.mineru.example
  fi
  if variant_has_vllm_kb; then
    printf '%s\n' .env.vllm-kb.example
  fi
  if variant_has_vllm_audio; then
    printf '%s\n' .env.vllm-audio.example
  fi
}

load_package_env() {
  local project_mode="${1:-next}"
  local file
  local line
  local key
  local value
  local requested_webui_bind="${WEBUI_BIND_HOST+x}"
  local -A explicit_startup=()
  for key in API_PORT WEBUI_PORT API_BIND_HOST WEBUI_BIND_HOST WEBUI_TLS_CERT WEBUI_TLS_KEY COMPOSE_PROJECT_NAME CONFIG_FILE RUNTIME_ROOT; do
    if [[ -v $key ]]; then explicit_startup[$key]=1; fi
  done
  # A deployment-level VM requirement or --vm-sandbox takes precedence over
  # the Docker package default. Explicitly conflicting exports still fail.
  if [[ "${TASI_REQUIRE_VM:-}" =~ ^[Tt][Rr][Uu][Ee]$ && ! -v TASI_EXECUTION_BACKEND ]] &&
     grep -q '^DOCKER_SANDBOX_INCLUDED=true$' package.env 2>/dev/null; then
    export TASI_EXECUTION_BACKEND=
  fi
  for file in .env.mineru .env.vllm-kb .env.vllm-audio .env package.env; do
    [ -f "${file}" ] || continue
    while IFS= read -r line || [ -n "${line}" ]; do
      line="$(trim_value "${line}")"
      case "${line}" in
        ""|\#*)
          continue
          ;;
        export\ *)
          line="$(trim_value "${line#export }")"
          ;;
      esac
      case "${line}" in
        *=*) ;;
        *) continue ;;
      esac
      key="$(trim_value "${line%%=*}")"
      value="$(trim_value "${line#*=}")"
      if [[ "$value" == \"*\" || "$value" == \'*\' ]]; then
        value="${value:1:-1}"
      fi
      if [ "${key}" = "VLLM_RUNTIME" ] && [ -n "$(printenv VLLM_RUNTIME 2>/dev/null || true)" ]; then
        continue
      fi
      case "${key}" in
        PACKAGE_WEBUI_BIND_HOST)
          if [[ "$file" == package.env && -z "$requested_webui_bind" && -n "$value" &&
                "${TASI_ALLOW_LOCAL_EXECUTION:-false}" != [Tt][Rr][Uu][Ee] ]]; then
            export WEBUI_BIND_HOST="$value"
          fi
          continue
          ;;
        API_BIND_HOST|WEBUI_BIND_HOST|WEBUI_TLS_CERT|WEBUI_TLS_KEY|TASI_ALLOW_REGISTRATION|SANDBOX_DOCKER_ENABLED|TASI_REQUIRE_VM|TASI_ALLOW_LOCAL_EXECUTION|TASI_EXECUTION_BACKEND|TASI_DOCKER_RUNTIME|TASI_DOCKER_USERS|TASI_DEPLOYMENT_ID|TASI_ONLINE_EXCLUDE|TASI_VM_HOST|TASI_VM_PORT|TASI_VM_USERS|TASI_VM_CA|TASI_VM_CERT|TASI_VM_KEY)
          if [[ -v ${key} ]]; then
            continue
          fi
          ;;
      esac
      export "${key}=${value}"
    done < "${file}"
  done
  if [[ -f workspace/.tasi-startup.json ]]; then
    local startup_values
    startup_values="$(python3 ./startup_settings.py package)" || return 1
    while IFS='=' read -r key value; do
      [[ -n "$key" ]] || continue
      if [[ "$project_mode" == active && "$key" == COMPOSE_PROJECT_NAME ]]; then continue; fi
      if [[ -z "${explicit_startup[$key]:-}" ]]; then export "${key}=${value}"; fi
    done <<< "$startup_values"
  fi
  if [[ "$project_mode" == active && -z "${explicit_startup[COMPOSE_PROJECT_NAME]:-}" && -f .bootstrap/active-project ]]; then
    IFS= read -r value < .bootstrap/active-project || return 1
    [[ "$value" =~ ^[a-z0-9][a-z0-9_-]{0,62}$ ]] || return 1
    export COMPOSE_PROJECT_NAME="$value"
  fi
  # Match the API's case/space normalization on start, stop and uninstall.
  local backend
  backend="$(trim_value "${TASI_EXECUTION_BACKEND:-}")"
  if [[ "${backend,,}" == docker ]]; then
    export TASI_EXECUTION_BACKEND=docker
  fi
  export DEFAULT_ADMIN_USERNAME="${DEFAULT_ADMIN_USERNAME:-admin}"
  PACKAGE_ENV_LOADED=true
}

package_default_services() {
  printf '%s\n' api webui
  if variant_has_mineru; then
    printf '%s\n' mineru-openai-server
  fi
  if variant_has_vllm_kb; then
    printf '%s\n' vllm-embedding vllm-rerank vllm-image-embedding
  fi
  if variant_has_vllm_audio; then
    printf '%s\n' vllm-asr vllm-tts
  fi
}

sync_one_env_defaults() {
  local example_file="$1"
  local target_file="$2"
  local line existing_mode=false
  local key
  if [ ! -f "${example_file}" ]; then
    return
  fi
  if [ ! -f "${target_file}" ]; then
    cp "${example_file}" "${target_file}"
    echo "Created ${target_file} from ${example_file}."
    return
  fi
  # An upgrade must not opt an existing VM/local installation into Docker or
  # broaden a manually configured controller's user list.
  if [[ "$target_file" == .env ]] &&
     grep -Eq '^(TASI_EXECUTION_BACKEND|TASI_REQUIRE_VM|TASI_ALLOW_LOCAL_EXECUTION)=' "$target_file"; then
    existing_mode=true
  fi
  while IFS= read -r line || [ -n "${line}" ]; do
    case "${line}" in
      ""|\#*) continue ;;
      *=*) ;;
      *) continue ;;
    esac
    key="${line%%=*}"
    if [[ "$existing_mode" == true && ( "$key" == TASI_EXECUTION_BACKEND || "$key" == TASI_DOCKER_USERS ) ]]; then
      continue
    fi
    if ! grep -q -E "^${key}=" "${target_file}" 2>/dev/null; then
      printf '%s\n' "${line}" >> "${target_file}"
    fi
  done < "${example_file}"
}

sync_env_defaults() {
  local example_file
  local target_file
  for example_file in $(package_env_example_files); do
    target_file="$(example_env_target "${example_file}")"
    sync_one_env_defaults "${example_file}" "${target_file}"
  done
  load_package_env
  WEBUI_TLS_VALIDATED=false
  INSTALL_SANDBOX_IMAGES=false
}

package_project_name() {
  printf '%s%s' "$(env_value COMPOSE_PROJECT_NAME tasi-agents)" "${EXECUTION_PROJECT_SUFFIX:-}"
}

package_network_name() {
  printf '%s_default' "$(package_project_name)"
}

package_container_name() {
  printf '%s-%s' "$(package_project_name)" "$1"
}

vllm_runtime() {
  case "$(env_value VLLM_RUNTIME cuda)" in
    ascend|npu)
      printf '%s\n' ascend
      ;;
    *)
      printf '%s\n' cuda
      ;;
  esac
}

vllm_runtime_is_ascend() {
  [ "$(vllm_runtime)" = "ascend" ]
}

vllm_runtime_image() {
  local image
  image="$(env_value VLLM_IMAGE "")"
  if vllm_runtime_is_ascend; then
    case "${image}" in
      ""|vllm-runtime:v0.21.0)
        printf '%s' "vllm-ascend-runtime:v0.23.0rc1-310p"
        ;;
      *)
        printf '%s' "${image}"
        ;;
    esac
  else
    case "${image}" in
      ""|vllm-ascend-runtime:v0.23.0rc1-310p)
        printf '%s' "vllm-runtime:v0.21.0"
        ;;
      *)
        printf '%s' "${image}"
        ;;
    esac
  fi
}

normalize_services_for_up() {
  local requested=("$@")
  local include_api=false
  local include_webui=false

  if [ "${#requested[@]}" -eq 0 ]; then
    mapfile -t requested <<< "$(package_default_services)"
  fi

  for service in "${requested[@]}"; do
    case "${service}" in
      all)
        mapfile -t requested <<< "$(package_default_services)"
        normalize_services_for_up "${requested[@]}"
        return
        ;;
      api)
        include_api=true
        ;;
      webui)
        include_api=true
        include_webui=true
        ;;
      mineru)
        printf '%s\n' mineru-openai-server
        ;;
      mineru-openai-server|vllm-embedding|vllm-rerank|vllm-image-embedding|vllm-asr|vllm-tts)
        printf '%s\n' "${service}"
        ;;
      kb)
        printf '%s\n' vllm-embedding vllm-rerank vllm-image-embedding
        ;;
      audio)
        printf '%s\n' vllm-asr vllm-tts
        ;;
      *)
        echo "Unknown service: ${service}" >&2
        echo "Allowed services: api webui mineru-openai-server vllm-embedding vllm-rerank vllm-image-embedding vllm-asr vllm-tts" >&2
        echo "Allowed groups: all kb audio mineru" >&2
        return 1
        ;;
    esac
  done

  if [ "${include_api}" = "true" ]; then
    printf '%s\n' api
  fi
  if [ "${include_webui}" = "true" ]; then
    printf '%s\n' webui
  fi
}

normalize_services() {
  if [ "$#" -eq 0 ]; then
    package_default_services
    return
  fi

  local service
  for service in "$@"; do
    case "${service}" in
      all)
        package_default_services
        ;;
      api|webui|mineru-openai-server|vllm-embedding|vllm-rerank|vllm-image-embedding|vllm-asr|vllm-tts)
        printf '%s\n' "${service}"
        ;;
      mineru)
        printf '%s\n' mineru-openai-server
        ;;
      kb)
        printf '%s\n' vllm-embedding vllm-rerank vllm-image-embedding
        ;;
      audio)
        printf '%s\n' vllm-asr vllm-tts
        ;;
      *)
        echo "Unknown service: ${service}" >&2
        echo "Allowed services: api webui mineru-openai-server vllm-embedding vllm-rerank vllm-image-embedding vllm-asr vllm-tts" >&2
        echo "Allowed groups: all kb audio mineru" >&2
        return 1
        ;;
    esac
  done
}

docker_cli_prepare() {
  mkdir -p config data log
  local network
  network="$(package_network_name)"
  if ! docker network inspect "${network}" >/dev/null 2>&1; then
    docker network create "${network}" >/dev/null
  fi
}

EXECUTION_OPTION=""
SANDBOX_OPTION=""
set_execution_option() {
  local mode="$1"
  if [[ -n "$EXECUTION_OPTION" && "$EXECUTION_OPTION" != "$mode" ]]; then
    echo "--sandbox, --local-dev and --vm-* are mutually exclusive." >&2
    return 1
  fi
  EXECUTION_OPTION="$mode"
  case "$mode" in
    --local-dev) export TASI_REQUIRE_VM=false TASI_ALLOW_LOCAL_EXECUTION=true ;;
    --vm-sandbox) export TASI_REQUIRE_VM=true ;;
    --sandbox)
      export TASI_EXECUTION_BACKEND=docker TASI_REQUIRE_VM=false TASI_ALLOW_LOCAL_EXECUTION=false
      ;;
    *) return 1 ;;
  esac
}

set_sandbox_option() {
  case "$1" in
    kata|docker) ;;
    *) echo "--sandbox requires kata or docker." >&2; return 1 ;;
  esac
  if [[ -n "$SANDBOX_OPTION" && "$SANDBOX_OPTION" != "$1" ]]; then
    echo "Choose only one --sandbox mode." >&2
    return 1
  fi
  set_execution_option --sandbox || return 1
  SANDBOX_OPTION="$1"
  export TASI_DOCKER_RUNTIME="$1"
}

save_sandbox_option() {
  [[ -n "$SANDBOX_OPTION" ]] || return 0
  local tmp
  tmp="$(mktemp ./.sandbox-option.XXXXXX)" || return 1
  if ! awk '!/^[[:space:]]*(export[[:space:]]+)?(TASI_DOCKER_RUNTIME|TASI_EXECUTION_BACKEND|TASI_REQUIRE_VM|TASI_ALLOW_LOCAL_EXECUTION)[[:space:]]*=/' .env > "$tmp" ||
     ! printf 'TASI_DOCKER_RUNTIME=%s\nTASI_EXECUTION_BACKEND=docker\nTASI_REQUIRE_VM=false\nTASI_ALLOW_LOCAL_EXECUTION=false\n' "$SANDBOX_OPTION" >> "$tmp" ||
     ! mv -f -- "$tmp" .env; then
    rm -f -- "$tmp"
    return 1
  fi
}

set_vm_startup_option() {
  local key
  if [[ -z "$2" || "$2" == --* ]]; then
    echo "$1 requires a value." >&2
    return 1
  fi
  case "$1" in
    --vm-host) key=TASI_VM_HOST ;;
    --vm-port) key=TASI_VM_PORT ;;
    --vm-users) key=TASI_VM_USERS ;;
    --vm-ca) key=TASI_VM_CA ;;
    --vm-cert) key=TASI_VM_CERT ;;
    --vm-key) key=TASI_VM_KEY ;;
    *) return 1 ;;
  esac
  set_execution_option --vm-sandbox || return 1
  export "${key}=$2"
}

prepare_local_ports() {
  local setting key value
  # Compose and the CLI both use these as the host side of each port mapping.
  # Include optional inference services when starting a full development stack.
  for setting in API_PORT=10706 WEBUI_PORT=8501 MINERU_OPENAI_PORT=30000 \
                 VLLM_EMBEDDING_PORT=30010 VLLM_RERANK_PORT=30011 VLLM_IMAGE_EMBEDDING_PORT=30014 \
                 VLLM_ASR_PORT=30012 VLLM_TTS_PORT=30013; do
    key="${setting%%=*}"
    value="${!key:-${setting#*=}}"
    if ! [[ "$value" =~ ^[1-9][0-9]{0,4}$ ]] || (( value > 65535 )); then
      echo "Local development requires a numeric port for $key and only binds 127.0.0.1." >&2
      return 1
    fi
    case "$key" in
      API_PORT|WEBUI_PORT) export "$key=$value" ;;
      *) export "$key=127.0.0.1:$value" ;;
    esac
  done
}

prepare_vm_client() {
  local key value path digest
  export TASI_REQUIRE_VM="${TASI_REQUIRE_VM:-true}"
  export TASI_ALLOW_LOCAL_EXECUTION="${TASI_ALLOW_LOCAL_EXECUTION:-false}"
  export SANDBOX_DOCKER_ENABLED="${SANDBOX_DOCKER_ENABLED:-false}"
  for key in TASI_REQUIRE_VM TASI_ALLOW_LOCAL_EXECUTION SANDBOX_DOCKER_ENABLED; do
    value="${!key}"
    case "${value,,}" in
      true|false) export "${key}=${value,,}" ;;
      *) echo "Invalid ${key}. Use true or false." >&2; return 1 ;;
    esac
  done
  VM_SETTINGS_PRESENT=false
  if [[ -n "${TASI_VM_HOST:-}${TASI_VM_PORT:-}${TASI_VM_USERS:-}${TASI_VM_CA:-}${TASI_VM_CERT:-}${TASI_VM_KEY:-}" ]]; then
    VM_SETTINGS_PRESENT=true
  fi
  VM_CLIENT_DOCKER_ARGS=(
    -e "TASI_REQUIRE_VM=$TASI_REQUIRE_VM" -e "TASI_ALLOW_LOCAL_EXECUTION=$TASI_ALLOW_LOCAL_EXECUTION"
  )
  if [[ "${TASI_EXECUTION_BACKEND:-}" == docker ]]; then
    case "${TASI_DOCKER_RUNTIME:=kata}" in
      kata|docker) export TASI_DOCKER_RUNTIME ;;
      *) echo "TASI_DOCKER_RUNTIME must be kata or docker." >&2; return 1 ;;
    esac
    if [[ ( -n "$SANDBOX_OPTION" || "$TASI_DOCKER_RUNTIME" == docker ) && "${DOCKER_SANDBOX_INCLUDED:-false}" != true ]]; then
      echo "The selected sandbox mode requires a package with bundled Docker execution images." >&2
      return 1
    fi
    if [[ "$TASI_REQUIRE_VM" != false || "$TASI_ALLOW_LOCAL_EXECUTION" != false || "$SANDBOX_DOCKER_ENABLED" != false ]]; then
      echo "TASI_EXECUTION_BACKEND=docker requires TASI_REQUIRE_VM=false, TASI_ALLOW_LOCAL_EXECUTION=false and SANDBOX_DOCKER_ENABLED=false." >&2
      return 1
    fi
    if [[ "$VM_SETTINGS_PRESENT" == true ]]; then
      echo "TASI_EXECUTION_BACKEND=docker and VM node settings are mutually exclusive." >&2
      return 1
    fi
    export TASI_DOCKER_USERS="${TASI_DOCKER_USERS:-}"
    if [[ -n "$TASI_DOCKER_USERS" && "$TASI_DOCKER_USERS" != '*' ]] &&
       [[ "$TASI_DOCKER_USERS" == *'*'* || ",$TASI_DOCKER_USERS," =~ ,[[:space:]]*, || "$TASI_DOCKER_USERS" =~ [[:cntrl:]] ]]; then
      echo "Specify comma-separated IDs, a single '*' or an empty value for TASI_DOCKER_USERS." >&2
      return 1
    fi
    VM_CLIENT_DOCKER_ARGS+=(
      -e TASI_EXECUTION_BACKEND=docker -e TASI_DOCKER_USERS
    )
    if [[ "$TASI_DOCKER_RUNTIME" == docker ]]; then
      VM_CLIENT_DOCKER_ARGS+=(-e TASI_DOCKER_RUNTIME=docker)
    fi
    return 0
  fi
  if [[ "$TASI_REQUIRE_VM" == false || "$TASI_ALLOW_LOCAL_EXECUTION" == true ]]; then
    if [[ "$TASI_REQUIRE_VM" != false || "$TASI_ALLOW_LOCAL_EXECUTION" != true ]]; then
      echo "Local development requires both TASI_REQUIRE_VM=false and TASI_ALLOW_LOCAL_EXECUTION=true." >&2
      return 1
    fi
    if [[ "$VM_SETTINGS_PRESENT" == true ]]; then
      echo "Local development and VM node settings are mutually exclusive." >&2
      return 1
    fi
    if [[ "${WEBUI_BIND_HOST:-127.0.0.1}" != 127.0.0.1 ]]; then
      echo "Local development requires WEBUI_BIND_HOST=127.0.0.1." >&2
      return 1
    fi
    export API_BIND_HOST=127.0.0.1 WEBUI_BIND_HOST=127.0.0.1
    prepare_local_ports
    return
  fi
  if [ "$SANDBOX_DOCKER_ENABLED" = true ]; then
    echo "VM mode and --docker-sandbox are mutually exclusive. Docker access requires --local-dev." >&2
    return 1
  fi
  if [ "$VM_SETTINGS_PRESENT" = false ]; then
    VM_CLIENT_DOCKER_ARGS+=(-e TASI_VM_USERS= -e TASI_VM_HOST=)
    echo "No VM node configured. Only tool-free chat is available."
    return 0
  fi
  export TASI_VM_HOST="${TASI_VM_HOST:-}"
  export TASI_VM_USERS="${TASI_VM_USERS:-}"
  if [[ -z "$TASI_VM_HOST" && -n "$TASI_VM_USERS" ]]; then
    echo "Set TASI_VM_HOST before granting tool access with TASI_VM_USERS." >&2
    return 1
  fi
  if [[ -n "$TASI_VM_HOST" && ! "$TASI_VM_HOST" =~ ^[A-Za-z0-9_.:-]+$ ]]; then
    echo "TASI_VM_HOST must be a node hostname or IP, without a URL scheme." >&2
    return 1
  fi
  export TASI_VM_PORT="${TASI_VM_PORT:-9743}"
  if ! [[ "${TASI_VM_PORT}" =~ ^[1-9][0-9]{0,4}$ ]] || (( TASI_VM_PORT > 65535 )); then
    echo "TASI_VM_PORT must be a port from 1 to 65535." >&2
    return 1
  fi
  if [[ "${TASI_VM_USERS}" == *'*'* && "${TASI_VM_USERS}" != '*' ]]; then
    echo "Specify either a comma-separated list or a single '*' for TASI_VM_USERS." >&2
    return 1
  fi
  for key in TASI_VM_CA TASI_VM_CERT TASI_VM_KEY; do
    path="${!key:-}"
    if ! [[ -f "$path" && -r "$path" && -s "$path" ]]; then
      echo "${key} requires a readable, nonempty PEM file." >&2
      return 1
    fi
    path="$(realpath -e -- "$path")" || return 1
    export "${key}=${path}"
  done
  if [[ -z "$TASI_VM_HOST" ]]; then
    echo "VM TLS files supplied. No deployment node address provided."
  fi
  # A replacement of either certificate at the same path must recreate the API.
  digest="$(cat -- "$TASI_VM_CA" "$TASI_VM_CERT" | sha256sum)" || return 1
  export TASI_VM_TLS_SHA256="${digest%% *}"
  VM_CLIENT_DOCKER_ARGS+=(
    -e "TASI_VM_USERS=$TASI_VM_USERS"
    -e "TASI_VM_HOST=$TASI_VM_HOST" -e "TASI_VM_PORT=$TASI_VM_PORT"
    -e TASI_VM_CA=/run/tasi-vm/node-ca.pem
    -e TASI_VM_CERT=/run/tasi-vm/client.pem
    -e TASI_VM_KEY=/run/tasi-vm/client-key.pem
    --mount "type=bind,\"source=${TASI_VM_CA//\"/\"\"}\",target=/run/tasi-vm/node-ca.pem,readonly"
    --mount "type=bind,\"source=${TASI_VM_CERT//\"/\"\"}\",target=/run/tasi-vm/client.pem,readonly"
    --mount "type=bind,\"source=${TASI_VM_KEY//\"/\"\"}\",target=/run/tasi-vm/client-key.pem,readonly"
  )
}

packaged_execution_controller() {
  [[ "${DOCKER_SANDBOX_INCLUDED:-false}" == true && "${TASI_EXECUTION_BACKEND:-}" == docker ]]
}

execution_deployment_id() {
  local file=.execution-deployment-id id="${TASI_DEPLOYMENT_ID:-}" present=false
  if [[ -n "$id" && ! "$id" =~ ^[0-9a-f]{16}$ ]]; then
    echo "TASI_DEPLOYMENT_ID must be 16 lowercase hexadecimal characters." >&2
    return 1
  fi
  if [[ -e "$file" || -L "$file" ]]; then
    present=true
    if [[ ! -f "$file" || -L "$file" ]]; then
      echo "Expected a regular $file in the package directory." >&2
      return 1
    fi
    id="$(<"$file")" || return 1
    if [[ ! "$id" =~ ^[0-9a-f]{16}$ || "${TASI_DEPLOYMENT_ID:-$id}" != "$id" ]]; then
      echo "Invalid or conflicting $file. Restore the original deployment ID." >&2
      return 1
    fi
  fi
  if [[ "$present" == false ]]; then
    if [[ -z "$id" ]]; then
      id="$(od -An -N8 -tx1 /dev/urandom | tr -d '[:space:]')" || return 1
    fi
    [[ "$id" =~ ^[0-9a-f]{16}$ ]] || return 1
    (umask 077; set -C; printf '%s\n' "$id" > "$file") || return 1
  fi
  printf '%s' "$id"
}

runc_execution_deployment_id() {
  local digest
  digest="$(printf 'tasi-runc:%s' "$1" | sha256sum)" || return 1
  printf '%s' "${digest:0:16}"
}

prepare_packaged_execution() {
  local deployment volumes docker_deployment
  packaged_execution_controller || return 0
  deployment="$(execution_deployment_id)" || return 1
  volumes="$(docker volume ls --filter "label=io.tasi.execution=$deployment" --format '{{.Name}}')" || return 1
  EXECUTION_DEPLOYMENT="$deployment"
  EXECUTION_CONTROLLER="tasi-execution-controller-$deployment"
  EXECUTION_LINK="tasi-execution-link-$deployment"
  EXECUTION_PROJECT_SUFFIX="-$deployment"
  EXECUTION_LAUNCH_ARGS=(--scoped)
  # Only a deployment that owns the legacy volumes can keep the legacy names.
  if ! grep -Fxq -e "tasi-execution-link-$deployment" -e "tasi-execution-state-$deployment" <<< "$volumes" &&
      grep -Fxq -e tasi-execution-link -e tasi-execution-state <<< "$volumes"; then
    EXECUTION_CONTROLLER=tasi-execution-controller
    EXECUTION_LINK=tasi-execution-link
    EXECUTION_PROJECT_SUFFIX=
    EXECUTION_LAUNCH_ARGS=()
  fi
  docker_deployment="$(runc_execution_deployment_id "$deployment")" || return 1
  EXECUTION_OTHER_CONTROLLER="tasi-execution-controller-$docker_deployment"
  if [[ "${TASI_DOCKER_RUNTIME:-kata}" == docker ]]; then
    EXECUTION_OTHER_CONTROLLER="$EXECUTION_CONTROLLER"
    EXECUTION_DEPLOYMENT="$docker_deployment"
    EXECUTION_CONTROLLER="tasi-execution-controller-$docker_deployment"
    EXECUTION_LINK="tasi-execution-link-$docker_deployment"
    EXECUTION_LAUNCH_ARGS=(--scoped)
  fi
}

start_packaged_controller() {
  packaged_execution_controller || return 0
  if [[ "$(docker container inspect -f '{{.State.Running}}' "$EXECUTION_OTHER_CONTROLLER" 2>/dev/null)" == true ]]; then
    echo "The other sandbox mode is running. Let its tasks finish and run ./shutdown.sh before switching." >&2
    return 1
  fi
  if ! bash ./start_execution_controller.sh "$(env_value APP_VERSION latest)" "$EXECUTION_DEPLOYMENT" "${EXECUTION_LAUNCH_ARGS[@]}"; then
    echo "Bundled Docker controller startup failed for $EXECUTION_CONTROLLER." >&2
    return 1
  fi
}

stop_packaged_controller() {
  local target container owner
  packaged_execution_controller || return 0
  target="$(docker container inspect -f '{{.Id}} {{index .Config.Labels "io.tasi.execution"}}' \
    "$EXECUTION_CONTROLLER" 2>/dev/null)" || return 0
  read -r container owner <<< "$target"
  if [[ "$owner" != "$EXECUTION_DEPLOYMENT" || ! "$container" =~ ^[0-9a-f]{64}$ ]]; then
    echo "Leaving the Docker controller untouched. It belongs to another deployment." >&2
    return 1
  fi
  # The controller stops up to four user containers sequentially (8 s each).
  docker stop --time 60 "$container" >/dev/null || return 1
  if [[ "$1" == remove ]]; then
    docker rm "$container" >/dev/null || return 1
  fi
}

verify_execution_images() {
  # An externally installed controller may not have passed our bundled launcher.
  local metadata controller worker isolation labels
  metadata="$(docker container inspect -f '{{.Image}} {{index .Config.Labels "io.tasi.worker-image"}} {{index .Config.Labels "io.tasi.isolation"}}' \
    "${EXECUTION_CONTROLLER:-tasi-execution-controller}")" || return 1
  read -r controller worker isolation <<< "$metadata"
  [[ "$controller" =~ ^sha256:[0-9a-f]{64}$ && "$worker" =~ ^sha256:[0-9a-f]{64}$ && "$isolation" == kata-v1 ]] || return 1
  labels="$(docker image inspect -f '{{index .Config.Labels "io.tasi.isolation"}}' "$controller" "$worker")" || return 1
  [[ "$labels" == $'kata-v1\nkata-v1' ]] || return 1
  if [[ "${TASI_DOCKER_RUNTIME:-kata}" == docker ]]; then
    labels="$(docker image inspect -f '{{index .Config.Labels "io.tasi.runc"}}' "$controller" "$worker")" || return 1
    [[ "$labels" == $'1\n1' ]] || return 1
  fi
}

preflight_vm_client() {
  # Fail before replacing running services. A pre-VM API image must never start.
  if [[ "${TASI_EXECUTION_BACKEND:-}" == docker ]]; then
    local probe_status=0 mode="${TASI_DOCKER_RUNTIME:-kata}"
    VM_CLIENT_DOCKER_ARGS+=(--mount "type=volume,src=${EXECUTION_LINK:-tasi-execution-link},dst=/run/tasi-execution,readonly")
    if ! verify_execution_images; then
      echo "Docker execution preflight failed. The kata-v1 image contract and $mode runtime are required." >&2
      return 1
    fi
    docker run --rm --pull never --network none "${VM_CLIENT_DOCKER_ARGS[@]}" --entrypoint python \
      "tasi-agents/api:$(env_value APP_VERSION latest)" -c \
      'import os
from src.agent import vm
from src.agent.vm import wire
if not (vm.required() and vm.docker_execution()):
    raise SystemExit(1)
mode = os.getenv("TASI_DOCKER_RUNTIME", "kata")
if mode == "docker" and str(vm.controller_socket()) != "/run/tasi-execution/docker-v1.sock":
    raise SystemExit(1)
if mode == "kata" and str(vm.CONTROLLER_SOCKET) != "/run/tasi-execution/kata-v1.sock":
    raise SystemExit(1)
inventory = wire.admin("instances")
if (not isinstance(inventory, dict) or type(inventory.get("isolation_ready")) is not bool
    or inventory.get("sandbox_mode", "kata") != mode):
    raise SystemExit(1)
raise SystemExit(0 if inventory["isolation_ready"] else 78)' >/dev/null || probe_status=$?
    # 78 means the controller replied and is enforcing its paused state.
    if [[ "$probe_status" == 78 ]]; then
      if [[ "${INSTALL_SANDBOX_IMAGES:-false}" == true ]]; then
        echo "$mode sandbox unavailable. Installation stopped before importing sandbox images and starting services." >&2
        if [[ "$mode" == kata ]]; then echo "Run 'bash ./install_kata.sh --check'." >&2; fi
        echo "Check 'docker logs --tail 80 ${EXECUTION_CONTROLLER:-tasi-execution-controller}'." >&2
        return 1
      fi
      echo "$mode sandbox unavailable. Tools are paused. Chat and read-only search remain available." >&2
    elif [[ "$probe_status" != 0 ]]; then
      echo "Docker execution preflight failed. Check the API image and the service on ${EXECUTION_LINK:-tasi-execution-link}." >&2
      return 1
    fi
    return 0
  fi
  if ! docker run --rm --network none "${VM_CLIENT_DOCKER_ARGS[@]}" --entrypoint python \
    "tasi-agents/api:$(env_value APP_VERSION latest)" -c \
    'import os
from importlib.util import find_spec
from src.agent.vm import required
from src.agent.vm.wire import tls_context
if not required() or not find_spec("src.agent.vm.client"):
    raise SystemExit(1)
if os.environ.get("TASI_VM_CA"):
    tls_context()' >/dev/null; then
    echo "VM preflight failed. Check the release image, CA and API client key pair." >&2
    return 1
  fi
}

docker_cli_start_api() {
  local root
  local image
  local container
  local -a DOCKER_ENV_FILE_ARGS
  local sandbox_args=("${VM_CLIENT_DOCKER_ARGS[@]}")
  root="$(pwd -P)"
  image="tasi-agents/api:$(env_value APP_VERSION latest)"
  container="$(package_container_name api)"
  docker_env_file_args
  if [[ "$TASI_REQUIRE_VM" == false && "$TASI_ALLOW_LOCAL_EXECUTION" == true && "$SANDBOX_DOCKER_ENABLED" == true ]]; then
    sandbox_args+=(
      -e DOCKER_HOST=unix:///var/run/docker.sock
      -e TASI_SANDBOX_REQUIRE_ISOLATION=true
      -e "TASI_SANDBOX_HOST_WORKSPACE_BASE=${SANDBOX_HOST_WORKSPACE_BASE:?}"
      --mount type=bind,source=/var/run/docker.sock,target=/var/run/docker.sock
    )
  fi

  docker rm -f "${container}" >/dev/null 2>&1 || true
  docker run -d --pull never \
    --name "${container}" \
    --restart unless-stopped \
    --network "$(package_network_name)" \
    --network-alias api \
    --add-host "host.docker.internal:host-gateway" \
    -e "API_BIND_HOST=${API_BIND_HOST:-0.0.0.0}" -e "WEBUI_BIND_HOST=${WEBUI_BIND_HOST:-0.0.0.0}" \
    -e "API_PORT=$(env_value API_PORT 10706)" -e "WEBUI_PORT=$(env_value WEBUI_PORT 8501)" \
    -e "COMPOSE_PROJECT_NAME=$(env_value COMPOSE_PROJECT_NAME tasi-agents)" -e WEBUI_TLS_CERT -e WEBUI_TLS_KEY \
    -e "CONFIG_FILE=$(env_value CONFIG_FILE config/config.yaml)" \
    -e "RUNTIME_ROOT=/app" \
    -e "TASI_ALLOW_REGISTRATION=${TASI_ALLOW_REGISTRATION:-false}" \
    -e "TASI_COOKIE_SECURE=${TASI_COOKIE_SECURE:-true}" \
    -e DEFAULT_ADMIN_USERNAME -e DEFAULT_ADMIN_PASSWORD -e DEFAULT_ADMIN_PHONE \
    -e TASI_MCP_OAUTH_REDIRECT_URI \
    -e TASI_MCP_OAUTH_PROFILES \
    -e TASI_MCP_OAUTH_KEY \
    -e TASI_MCP_OAUTH_MANAGED_KEY \
    -e TASI_ALLOWED_ORIGINS \
    -e "WORKSPACE_BASE_PATH=$(env_value WORKSPACE_BASE_PATH workspace)" \
    -e "LOG_LEVEL=$(env_value LOG_LEVEL "")" \
    -e "LOG_PATH=$(env_value LOG_PATH "")" \
    -e "MINERU_BACKEND=$(env_value MINERU_BACKEND vlm-http-client)" \
    -e "MINERU_SERVER_URL=$(env_value MINERU_SERVER_URL http://mineru-openai-server:30000)" \
    -e "EMBEDDING_MODEL_NAME=$(env_value EMBEDDING_MODEL_NAME "")" \
    -e "EMBEDDING_BASE_URL=$(env_value EMBEDDING_BASE_URL "")" \
    -e "EMBEDDING_API_KEY=$(env_value EMBEDDING_API_KEY "")" \
    -e "EMBEDDING_PARAMS=$(env_value EMBEDDING_PARAMS "")" \
    -e "EMBEDDING_TIMEOUT=$(env_value EMBEDDING_TIMEOUT "")" \
    -e "EMBEDDING_BATCH_SIZE=$(env_value EMBEDDING_BATCH_SIZE "")" \
    -e "IMAGE_MODEL_NAME=$(env_value IMAGE_MODEL_NAME "")" \
    -e "IMAGE_BASE_URL=$(env_value IMAGE_BASE_URL "")" \
    -e "IMAGE_ENDPOINT=$(env_value IMAGE_ENDPOINT "")" \
    -e "IMAGE_API_KEY=$(env_value IMAGE_API_KEY "")" \
    -e "IMAGE_PARAMS=$(env_value IMAGE_PARAMS "")" \
    -e "IMAGE_EMBEDDING_DIM=$(env_value IMAGE_EMBEDDING_DIM "")" \
    -e "IMAGE_TIMEOUT=$(env_value IMAGE_TIMEOUT "")" \
    -e "IMAGE_API_FORMAT=$(env_value IMAGE_API_FORMAT "")" \
    -e "DOCUMENT_INDEX_IMAGES=$(env_value DOCUMENT_INDEX_IMAGES "")" \
    -e "DOCUMENT_IMAGE_CAPTION_ENABLED=$(env_value DOCUMENT_IMAGE_CAPTION_ENABLED "")" \
    -e "DOCUMENT_IMAGE_CAPTION_MODEL=$(env_value DOCUMENT_IMAGE_CAPTION_MODEL "")" \
    -e "DOCUMENT_IMAGE_CAPTION_BASE_URL=$(env_value DOCUMENT_IMAGE_CAPTION_BASE_URL "")" \
    -e "DOCUMENT_IMAGE_CAPTION_ENDPOINT=$(env_value DOCUMENT_IMAGE_CAPTION_ENDPOINT "")" \
    -e "DOCUMENT_IMAGE_CAPTION_API_KEY=$(env_value DOCUMENT_IMAGE_CAPTION_API_KEY "")" \
    -e "DOCUMENT_IMAGE_CAPTION_TIMEOUT=$(env_value DOCUMENT_IMAGE_CAPTION_TIMEOUT "")" \
    -e "DOCUMENT_IMAGE_CAPTION_PROMPT=$(env_value DOCUMENT_IMAGE_CAPTION_PROMPT "")" \
    -e "PADDLEOCR_CACHE_HOME=$(env_value PADDLEOCR_CACHE_HOME "")" \
    -e "RERANK_MODEL_NAME=$(env_value RERANK_MODEL_NAME "")" \
    -e "RERANK_BASE_URL=$(env_value RERANK_BASE_URL "")" \
    -e "RERANK_API_KEY=$(env_value RERANK_API_KEY "")" \
    -e "RERANK_PARAMS=$(env_value RERANK_PARAMS "")" \
    -e "RERANK_TIMEOUT=$(env_value RERANK_TIMEOUT "")" \
    -e "ASR_TYPE=$(env_value ASR_TYPE "")" \
    -e "ASR_BASE_URL=$(env_value ASR_BASE_URL "")" \
    -e "ASR_API_KEY=$(env_value ASR_API_KEY "")" \
    -e "ASR_MODEL=$(env_value ASR_MODEL "")" \
    -e "TTS_TYPE=$(env_value TTS_TYPE "")" \
    -e "TTS_BASE_URL=$(env_value TTS_BASE_URL "")" \
    -e "TTS_API_KEY=$(env_value TTS_API_KEY "")" \
    -e "TTS_MODEL=$(env_value TTS_MODEL "")" \
    -e "TTS_VOICE=$(env_value TTS_VOICE "")" \
    "${DOCKER_ENV_FILE_ARGS[@]}" \
    "${sandbox_args[@]}" \
    -p "${API_BIND_HOST:-0.0.0.0}:$(env_value API_PORT 10706):10706" \
    -v "${root}/config:/app/config" \
    -v "${root}/workspace:/app/workspace" \
    -v "${root}/data:/app/data" \
    -v "${root}/log:/app/log" \
    "${image}" >/dev/null
}

docker_cli_start_mineru_openai_server() {
  local image
  local container
  local device
  image="$(vllm_runtime_image)"
  container="$(package_container_name mineru-openai-server)"
  device="$(env_value MINERU_GPU_DEVICE 0)"

  docker rm -f "${container}" >/dev/null 2>&1 || true
  if vllm_runtime_is_ascend; then
    docker run -d \
      --name "${container}" \
      --restart unless-stopped \
      --network "$(package_network_name)" \
      --device "/dev/davinci${device}" \
      --device "/dev/davinci_manager" \
      --device "/dev/devmm_svm" \
      --device "/dev/hisi_hdc" \
      --shm-size "$(env_value VLLM_ASCEND_SHM_SIZE 1g)" \
      -e "MINERU_MODEL_SOURCE=local" \
      -e "ASCEND_RT_VISIBLE_DEVICES=${device}" \
      -p "$(env_value MINERU_OPENAI_PORT 30000):30000" \
      -v /usr/local/dcmi:/usr/local/dcmi \
      -v /usr/local/Ascend/driver/tools/hccn_tool:/usr/local/Ascend/driver/tools/hccn_tool \
      -v /usr/local/bin/npu-smi:/usr/local/bin/npu-smi \
      -v /usr/local/Ascend/driver/lib64/:/usr/local/Ascend/driver/lib64/ \
      -v /usr/local/Ascend/driver/version.info:/usr/local/Ascend/driver/version.info \
      -v /etc/ascend_install.info:/etc/ascend_install.info \
      --entrypoint mineru-openai-server \
      "${image}" --host 0.0.0.0 --port 30000 >/dev/null
    return
  fi

  docker run -d \
    --name "${container}" \
    --restart unless-stopped \
    --network "$(package_network_name)" \
    --gpus "device=${device}" \
    -e "MINERU_MODEL_SOURCE=local" \
    -e "NVIDIA_VISIBLE_DEVICES=${device}" \
    -p "$(env_value MINERU_OPENAI_PORT 30000):30000" \
    --entrypoint mineru-openai-server \
    "${image}" --host 0.0.0.0 --port 30000 >/dev/null
}

docker_cli_start_vllm_embedding() {
  docker_cli_start_vllm_service vllm-embedding "$(env_value VLLM_EMBEDDING_PORT 30010)" "$(env_value VLLM_EMBEDDING_GPU_DEVICE 0)" "$(env_value EMBEDDING_MODEL_NAME Qwen/Qwen3-Embedding-0.6B)" "--pooler-config.task embed"
}

docker_cli_start_vllm_rerank() {
  docker_cli_start_vllm_service vllm-rerank "$(env_value VLLM_RERANK_PORT 30011)" "$(env_value VLLM_RERANK_GPU_DEVICE 0)" "$(env_value RERANK_MODEL_NAME Qwen/Qwen3-Reranker-0.6B)" "--pooler-config.task classify"
}

docker_cli_start_vllm_image_embedding() {
  docker_cli_start_vllm_service vllm-image-embedding "$(env_value VLLM_IMAGE_EMBEDDING_PORT 30014)" "$(env_value VLLM_IMAGE_EMBEDDING_GPU_DEVICE 0)" "$(env_value VLLM_IMAGE_EMBEDDING_MODEL Qwen/Qwen3-VL-Embedding-2B)" "--runner pooling --pooler-config.task embed"
}

docker_cli_start_vllm_asr() {
  docker_cli_start_vllm_service vllm-asr "$(env_value VLLM_ASR_PORT 30012)" "$(env_value VLLM_ASR_GPU_DEVICE 0)" "$(env_value VLLM_ASR_MODEL Qwen/Qwen3-ASR-0.6B)" ""
}

docker_cli_start_vllm_tts() {
  docker_cli_start_vllm_service vllm-tts "$(env_value VLLM_TTS_PORT 30013)" "$(env_value VLLM_TTS_GPU_DEVICE 0)" "$(env_value VLLM_TTS_MODEL Qwen/Qwen3-TTS-12Hz-0.6B-Base)" ""
}

docker_cli_start_vllm_service() {
  local service="$1"
  local port="$2"
  local device="$3"
  local model="$4"
  local task_args="$5"
  local container
  container="$(package_container_name "${service}")"

  docker rm -f "${container}" >/dev/null 2>&1 || true
  if vllm_runtime_is_ascend; then
    docker run -d \
      --name "${container}" \
      --restart unless-stopped \
      --network "$(package_network_name)" \
      --device "/dev/davinci${device}" \
      --device "/dev/davinci_manager" \
      --device "/dev/devmm_svm" \
      --device "/dev/hisi_hdc" \
      --shm-size "$(env_value VLLM_ASCEND_SHM_SIZE 1g)" \
      -e "ASCEND_RT_VISIBLE_DEVICES=${device}" \
      -p "${port}:8000" \
      -v /usr/local/dcmi:/usr/local/dcmi \
      -v /usr/local/Ascend/driver/tools/hccn_tool:/usr/local/Ascend/driver/tools/hccn_tool \
      -v /usr/local/bin/npu-smi:/usr/local/bin/npu-smi \
      -v /usr/local/Ascend/driver/lib64/:/usr/local/Ascend/driver/lib64/ \
      -v /usr/local/Ascend/driver/version.info:/usr/local/Ascend/driver/version.info \
      -v /etc/ascend_install.info:/etc/ascend_install.info \
      "$(vllm_runtime_image)" \
      --host 0.0.0.0 --port 8000 --model "${model}" ${task_args} >/dev/null
    return
  fi

  docker run -d \
    --name "${container}" \
    --restart unless-stopped \
    --network "$(package_network_name)" \
    --gpus "device=${device}" \
    -e "NVIDIA_VISIBLE_DEVICES=${device}" \
    -p "${port}:8000" \
    "$(vllm_runtime_image)" \
    --host 0.0.0.0 --port 8000 --model "${model}" ${task_args} >/dev/null
}

set_webui_startup_option() {
  local key
  if [[ -z "$2" || "$2" == --* ]]; then
    echo "$1 requires a value." >&2
    return 1
  fi
  case "$1" in
    --host) key=WEBUI_BIND_HOST ;;
    --tls-cert) key=WEBUI_TLS_CERT ;;
    --tls-key) key=WEBUI_TLS_KEY ;;
  esac
  export "${key}=$2"
}

webui_tls_docker_args() {
  WEBUI_TLS_DOCKER_ARGS=()
  if [ -n "${WEBUI_TLS_CERT:-}" ]; then
    WEBUI_TLS_DOCKER_ARGS=(
      -e WEBUI_TLS_ENABLED=true
      --mount "type=bind,\"source=${WEBUI_TLS_CERT//\"/\"\"}\",target=/run/tasi-webui/cert.pem,readonly"
      --mount "type=bind,\"source=${WEBUI_TLS_KEY//\"/\"\"}\",target=/run/tasi-webui/key.pem,readonly"
    )
  fi
}

prepare_webui_tls() {
  local cert="${WEBUI_TLS_CERT:-}"
  local key="${WEBUI_TLS_KEY:-}"
  local digest rendered
  if [[ -z "${cert}" && -z "${key}" ]]; then
    return
  fi
  if ! [[ -f "${cert}" && -r "${cert}" && -s "${cert}" && -f "${key}" && -r "${key}" && -s "${key}" ]]; then
    echo "WebUI HTTPS requires readable, nonempty certificate and private key files." >&2
    return 1
  fi
  WEBUI_TLS_CERT="$(realpath -e -- "${cert}")" || return 1
  WEBUI_TLS_KEY="$(realpath -e -- "${key}")" || return 1
  digest="$(sha256sum < "${WEBUI_TLS_CERT}")" || return 1
  export WEBUI_TLS_CERT WEBUI_TLS_KEY TASI_COOKIE_SECURE=true
  export WEBUI_TLS_CERT_SHA256="${digest%% *}"

  # Check the mounted pair and image support before replacing running containers.
  webui_tls_docker_args
  rendered="$(docker run --rm --network none --pull never "${WEBUI_TLS_DOCKER_ARGS[@]}" \
    -e API_UPSTREAM=127.0.0.1:10706 "tasi-agents/webui:$(env_value APP_VERSION latest)" nginx -T)" || return 1
  if ! grep -Eq '^[[:space:]]*listen[[:space:]]+8501[[:space:]]+ssl;' <<< "${rendered}"; then
    echo "This WebUI image does not support HTTPS. Build or load an updated release image." >&2
    return 1
  fi
}

docker_cli_start_webui() {
  local image
  local container
  image="tasi-agents/webui:$(env_value APP_VERSION latest)"
  container="$(package_container_name webui)"
  webui_tls_docker_args

  docker rm -f "${container}" >/dev/null 2>&1 || true
  docker run -d --pull never \
    --name "${container}" \
    --restart unless-stopped \
    --network "$(package_network_name)" \
    --add-host "host.docker.internal:host-gateway" \
    -p "${WEBUI_BIND_HOST:-0.0.0.0}:$(env_value WEBUI_PORT 8501):8501" \
    "${WEBUI_TLS_DOCKER_ARGS[@]}" \
    "${image}" >/dev/null
}

docker_cli_up() {
  local services=()
  local normalized
  local service
  normalized="$(normalize_services_for_up "$@")" || return 1
  mapfile -t services <<< "${normalized}"
  if [[ -n "$SANDBOX_OPTION" && " ${services[*]} " != *" api "* ]]; then
    echo "--sandbox requires the API service." >&2
    return 1
  fi
  docker_cli_prepare
  for service in "${services[@]}"; do
    case "${service}" in
      api)
        docker_cli_start_api
        ;;
      webui)
        docker_cli_start_webui
        ;;
      mineru-openai-server)
        docker_cli_start_mineru_openai_server
        ;;
      vllm-embedding)
        docker_cli_start_vllm_embedding
        ;;
      vllm-rerank)
        docker_cli_start_vllm_rerank
        ;;
      vllm-image-embedding)
        docker_cli_start_vllm_image_embedding
        ;;
      vllm-asr)
        docker_cli_start_vllm_asr
        ;;
      vllm-tts)
        docker_cli_start_vllm_tts
        ;;
    esac
  done
}

docker_cli_stop() {
  local services=()
  local normalized
  local service
  normalized="$(normalize_services "$@")" || return 1
  mapfile -t services <<< "${normalized}"
  for service in "${services[@]}"; do
    docker stop "$(package_container_name "${service}")" >/dev/null 2>&1 || true
  done
}

docker_cli_down() {
  local project
  local containers=()
  project="$(package_project_name)"
  mapfile -t containers < <(docker ps -aq --filter "label=com.docker.compose.project=${project}" 2>/dev/null || true)
  if [ "${#containers[@]}" -gt 0 ]; then
    docker rm -f "${containers[@]}" >/dev/null 2>&1 || true
  fi

  docker rm -f "$(package_container_name vllm-tts)" >/dev/null 2>&1 || true
  docker rm -f "$(package_container_name vllm-asr)" >/dev/null 2>&1 || true
  docker rm -f "$(package_container_name vllm-image-embedding)" >/dev/null 2>&1 || true
  docker rm -f "$(package_container_name vllm-rerank)" >/dev/null 2>&1 || true
  docker rm -f "$(package_container_name vllm-embedding)" >/dev/null 2>&1 || true
  docker rm -f "$(package_container_name mineru-openai-server)" >/dev/null 2>&1 || true
  docker rm -f "$(package_container_name webui)" >/dev/null 2>&1 || true
  docker rm -f "$(package_container_name api)" >/dev/null 2>&1 || true
  docker network rm "$(package_network_name)" >/dev/null 2>&1 || true
}

compose_or_docker_up() {
  local normalized service check_vm=false
  local services=()
  # Both entry points load .env during sync_env_defaults, before validating
  # execution settings. Do not overwrite checked host/port values here.
  normalized="$(normalize_services_for_up "$@")" || return 1
  mapfile -t services <<< "${normalized}"
  prepare_packaged_execution || return 1
  if [[ -f .bootstrap/active-project ]]; then
    local active_project requested_project active_services
    IFS= read -r active_project < .bootstrap/active-project || return 1
    requested_project="$(env_value COMPOSE_PROJECT_NAME tasi-agents)"
    if [[ "$active_project" != "$requested_project" ]]; then
      active_services="$(docker ps --filter "network=$(COMPOSE_PROJECT_NAME="$active_project" package_network_name)" --format '{{.ID}}')" || return 1
      if [[ -n "$active_services" ]]; then
        echo "Stop the current deployment before applying the new project name." >&2
        return 1
      fi
    fi
  fi
  export VLLM_IMAGE="$(vllm_runtime_image)"
  compose_file_args
  for service in "${services[@]}"; do
    if [[ "$service" == api && ( "$TASI_REQUIRE_VM" == true || "${TASI_EXECUTION_BACKEND:-}" == docker ) ]]; then
      check_vm=true
      if [ "$VM_SETTINGS_PRESENT" = true ]; then
        COMPOSE_FILE_ARGS+=(-f docker-compose.vm.yml)
      fi
      continue
    fi
    if [ "${service}" = "api" ] && [ "${SANDBOX_DOCKER_ENABLED:-false}" = "true" ]; then
      if [ ! -S /var/run/docker.sock ]; then
        echo "Docker sandbox requires the local Linux socket at /var/run/docker.sock." >&2
        return 1
      fi
      case "${WORKSPACE_BASE_PATH:-workspace}" in
        workspace|./workspace|/app/workspace|'${RUNTIME_ROOT}/workspace') ;;
        *) echo "Docker sandbox requires the API workspace mounted at /app/workspace." >&2; return 1 ;;
      esac
      mkdir -p workspace || return 1
      SANDBOX_HOST_WORKSPACE_BASE="$(cd workspace && pwd -P)" || return 1
      export SANDBOX_HOST_WORKSPACE_BASE
      export TASI_LOCAL_DOCKER_APPROVED=true
      COMPOSE_FILE_ARGS+=(-f docker-compose.sandbox.yml)
    fi
    if [ "${service}" = "webui" ]; then
      if [[ "${WEBUI_TLS_VALIDATED:-false}" != true ]]; then prepare_webui_tls || return 1; fi
      if [ -n "${WEBUI_TLS_CERT:-}" ]; then
        COMPOSE_FILE_ARGS+=(-f docker-compose.webui-tls.yml)
      fi
      break
    fi
  done
  if [ "$check_vm" = true ]; then
    start_packaged_controller || return 1
    preflight_vm_client || return 1
    save_sandbox_option || return 1
    if [[ "${INSTALL_SANDBOX_IMAGES:-false}" == true ]] && packaged_execution_controller; then
      echo "==> Importing and verifying managed sandbox images"
      local root
      root="$(pwd -P)"
      [[ ! -L .bootstrap ]] || { echo "Refusing a linked bootstrap directory." >&2; return 1; }
      mkdir -m 700 -p .bootstrap || return 1
      docker run --rm --pull never --network none -i "${VM_CLIENT_DOCKER_ARGS[@]}" \
        -v "$root/.bootstrap:/run/tasi-bootstrap" \
        -v "$root/config:/app/config:ro" -v "$root/workspace:/app/workspace" \
        -v "$root/images/sandbox:/media/sandbox:ro" \
        -e RUNTIME_ROOT=/app -e WORKSPACE_BASE_PATH=/app/workspace \
        -e DEFAULT_ADMIN_USERNAME -e DEFAULT_ADMIN_PASSWORD -e DEFAULT_ADMIN_PHONE \
        --entrypoint python "tasi-agents/api:$(env_value APP_VERSION latest)" \
        -B - seed /media/sandbox < ./offline_sandbox.py || return 1
    fi
  fi
  if [[ "${TASI_EXECUTION_BACKEND:-}" == docker ]]; then
    docker_cli_up "${services[@]}" && remember_active_project
    return
  fi
  if compose --env-file .env "${COMPOSE_FILE_ARGS[@]}" up -d --remove-orphans "${services[@]}"; then
    remember_active_project
    return
  fi

  echo "Docker Compose failed. Falling back to docker CLI." >&2
  docker_cli_up "${services[@]}" && remember_active_project
}

remember_active_project() {
  local project tmp
  project="$(env_value COMPOSE_PROJECT_NAME tasi-agents)"
  [[ "$project" =~ ^[a-z0-9][a-z0-9_-]{0,62}$ && ! -L .bootstrap ]] || return 1
  mkdir -p -m 700 .bootstrap || return 1
  tmp="$(mktemp .bootstrap/project.XXXXXX)" || return 1
  printf '%s\n' "$project" > "$tmp" && mv -f -- "$tmp" .bootstrap/active-project
}

compose_or_docker_stop() {
  load_package_env active || return 1
  if [[ "${TASI_EXECUTION_BACKEND:-}" == docker ]]; then
    if packaged_execution_controller; then
      [[ -e .execution-deployment-id || -L .execution-deployment-id ]] || return 0
      prepare_packaged_execution || return 1
    fi
    docker_cli_stop "$@" || return 1
    if [[ "$#" == 0 || " $* " == *" all "* || " $* " == *" api "* ]]; then
      stop_packaged_controller stop || return 1
    fi
    return
  fi
  export VLLM_IMAGE="$(vllm_runtime_image)"
  compose_file_args
  if compose --env-file .env "${COMPOSE_FILE_ARGS[@]}" stop "$@"; then
    return
  fi

  echo "Docker Compose failed. Falling back to docker CLI." >&2
  docker_cli_stop "$@"
}

compose_or_docker_down() {
  load_package_env active || return 1
  if [[ "${TASI_EXECUTION_BACKEND:-}" == docker ]]; then
    if packaged_execution_controller; then
      [[ -e .execution-deployment-id || -L .execution-deployment-id ]] || return 0
      prepare_packaged_execution || return 1
    fi
    docker_cli_down || return 1
    stop_packaged_controller remove || return 1
    return
  fi
  export VLLM_IMAGE="$(vllm_runtime_image)"
  compose_file_args
  if compose --env-file .env "${COMPOSE_FILE_ARGS[@]}" down --remove-orphans; then
    return
  fi

  echo "Docker Compose failed. Falling back to docker CLI." >&2
  docker_cli_down
}

if [[ "${BASH_SOURCE[0]}" == "$0" ]]; then
  package_docker_usage
fi
