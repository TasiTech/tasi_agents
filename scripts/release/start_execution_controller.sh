#!/usr/bin/env bash
# Linux Docker host only. No public listener or platform data mounts.
set -euo pipefail
version=${1:?Usage: start_execution_controller.sh IMAGE_TAG DEPLOYMENT_HEX [--scoped|--trial]}
deployment=${2:?Use a stable 16-character lowercase hexadecimal deployment ID}
[[ "$version" =~ ^[a-zA-Z0-9][a-zA-Z0-9._-]{0,100}$ && "$deployment" =~ ^[0-9a-f]{16}$ ]]
controller=tasi-execution-controller
link=tasi-execution-link
ledger=tasi-execution-state
restart=unless-stopped
mode=${TASI_DOCKER_RUNTIME:-kata}
case "$mode" in
    kata) socket=kata-v1.sock ;;
    docker) socket=docker-v1.sock ;;
    *) echo "TASI_DOCKER_RUNTIME must be kata or docker." >&2; exit 2 ;;
esac
# The controller has no host network namespace. Capture local IPv4 addresses
# on the host before it starts, even without deployment-specific exclusions.
host_ipv4=$(hostname -I 2>/dev/null | awk '{
    for (i = 1; i <= NF; i++)
        if ($i ~ /^[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+$/ && $i !~ /^127\./) print $i
}' | paste -sd, -) || host_ipv4=
online=(--env "TASI_HOST_IPV4=$host_ipv4")
if [[ -n "${TASI_ONLINE_EXCLUDE:-}" ]]; then
    online+=(--env "TASI_ONLINE_EXCLUDE=$TASI_ONLINE_EXCLUDE")
fi
network_policy=$(printf '%s' "${TASI_ONLINE_EXCLUDE:-}" | sha256sum)
network_policy=${network_policy%% *}
# Allow only pre-provisioned whole GPU groups. Never unbind a host driver,
# infer ownership from nvidia-smi or pass a user-selected device path.
if [[ "$mode" == kata && -n "${TASI_KATA_GPU_GROUPS:-}" ]]; then
    [[ "$TASI_KATA_GPU_GROUPS" =~ ^[0-9]+(,[0-9]+)*$ ]] || exit 2
    IFS=, read -r -a groups <<< "$TASI_KATA_GPU_GROUPS"
    declare -A seen=()
    (( ${#groups[@]} <= 64 )) || exit 2
    for group in "${groups[@]}"; do
        [[ "$group" =~ ^(0|[1-9][0-9]{0,8})$ && ! -v "seen[$group]" ]] || exit 2
        seen[$group]=1
        [[ -c /dev/vfio/$group ]] || { echo "Missing VFIO group $group" >&2; exit 1; }
        slot=
        gpu=0
        for device in /sys/kernel/iommu_groups/"$group"/devices/*; do
            [[ -e "$device" && $(< "$device/vendor") == 0x10de &&
               $(basename "$(readlink -f "$device/driver")") == vfio-pci ]] || exit 1
            [[ -z "$slot" || "$slot" == "${device%.*}" ]] || exit 1
            slot=${device%.*}
            case $(< "$device/class") in
                0x030000|0x030200) gpu=$((gpu+1)) ;;
                0x040300) ;; # The same card's audio function.
                *) echo "Unexpected PCI function in group $group" >&2; exit 1 ;;
            esac
        done
        [[ "$gpu" == 1 ]] || exit 1
    done
    online+=(--env "TASI_KATA_GPU_GROUPS=$TASI_KATA_GPU_GROUPS")
fi
case "${3:-}" in
    --scoped) controller+=-$deployment; link+=-$deployment; ledger+=-$deployment ;;
    --trial) controller=tasi-execution-trial; link+=-trial; ledger+=-trial; restart=no ;;
    "") ;;
    *) exit 2 ;;
esac
volumes=("$link" "$ledger")
link_mount="type=volume,src=$link,dst=/run/tasi-execution"
dev_args=()
dev_socket_dir="${TASI_DEV_EXECUTION_SOCKET_DIR:-}"
if [[ -n "$dev_socket_dir" ]]; then
    if [[ "${3:-}" != --scoped || "$dev_socket_dir" != /* || "$dev_socket_dir" == *,* ||
          ! -d "$dev_socket_dir" || "$(realpath -- "$dev_socket_dir")" != "$dev_socket_dir" ||
          "$(stat -c '%u:%a' -- "$dev_socket_dir")" != "$EUID:700" ]]; then
        echo "The development controller requires --scoped and a private socket directory owned by the API user." >&2
        exit 2
    fi
    volumes=("$ledger")
    link_mount="type=bind,src=$dev_socket_dir,dst=/run/tasi-execution"
    restart=no
    dev_args=(--cap-add CHOWN --cap-add DAC_OVERRIDE
              --label "io.tasi.dev-socket=$dev_socket_dir" --label "io.tasi.dev-runtime=$mode"
              --env "TASI_DEV_EXECUTION_SOCKET_UID=$EUID")
fi
test -S /var/run/docker.sock
test -x /usr/bin/docker
worker_id=$(docker image inspect -f '{{.Id}}' "tasi-agents/execution-worker:$version")
controller_id=$(docker image inspect -f '{{.Id}}' "tasi-agents/execution-controller:$version")
# Validate immutable image IDs before touching volumes or restarting an old service.
for image in "$controller_id" "$worker_id"; do
    if [[ ! "$image" =~ ^sha256:[0-9a-f]{64}$ ]] ||
       [[ "$(docker image inspect -f '{{index .Config.Labels "io.tasi.isolation"}}' "$image")" != kata-v1 ]]; then
        echo "Both execution images must support Kata isolation (io.tasi.isolation=kata-v1)." >&2
        exit 1
    fi
    if [[ "$mode" == docker &&
          "$(docker image inspect -f '{{index .Config.Labels "io.tasi.runc"}}' "$image")" != 1 ]]; then
        echo "Both images must support the supervised runc sandbox." >&2
        exit 1
    fi
done
test "$(docker image inspect -f '{{index .Config.Labels "io.tasi.session-worker"}}' "$worker_id")" = 1
for volume in "${volumes[@]}"; do
    if ! docker volume inspect "$volume" >/dev/null 2>&1; then
        docker volume create --label "io.tasi.execution=$deployment" "$volume" >/dev/null
    fi
    if [[ "$(docker volume inspect -f '{{index .Labels "io.tasi.execution"}}' "$volume")" != "$deployment" ]]; then
        echo "Docker volume $volume does not belong to TASI deployment $deployment." >&2
        exit 1
    fi
done
if docker container inspect "$controller" >/dev/null 2>&1; then
    if [[ -n "$dev_socket_dir" ]]; then
        test "$(docker inspect -f '{{index .Config.Labels "io.tasi.dev-socket"}}' "$controller")" = "$dev_socket_dir"
        test "$(docker inspect -f '{{index .Config.Labels "io.tasi.dev-runtime"}}' "$controller")" = "$mode"
    fi
    test "$(docker inspect -f '{{.Image}}' "$controller")" = "$controller_id"
    test "$(docker inspect -f '{{index .Config.Labels "io.tasi.isolation"}}' "$controller")" = kata-v1
    test "$(docker inspect -f '{{index .Config.Labels "io.tasi.execution"}}' "$controller")" = "$deployment"
    test "$(docker inspect -f '{{index .Config.Labels "io.tasi.worker-image"}}' "$controller")" = "$worker_id"
    running_policy=$(docker inspect -f '{{index .Config.Labels "io.tasi.network-policy"}}' "$controller")
    if [[ "$running_policy" != "$network_policy" &&
          ( -v TASI_ONLINE_EXCLUDE || "$running_policy" =~ ^[0-9a-f]{64}$ ) ]]; then
        echo "Network configuration differs for $controller. Drain tasks and recreate the controller with the configured TASI_ONLINE_EXCLUDE." >&2
        exit 1
    fi
    if [[ "$(docker inspect -f '{{.State.Running}}' "$controller")" != true ]]; then
        docker start "$controller" >/dev/null
    fi
else
    runtime_env=()
    if [[ "$mode" == docker ]]; then runtime_env=(--runtime=runc --env TASI_DOCKER_RUNTIME=docker); fi
    docker run -d --pull never --name "$controller" --restart "$restart" --stop-timeout 60 --network none \
        --read-only --cap-drop ALL --security-opt no-new-privileges --pids-limit 512 \
        --cpus 2 --memory 1g --tmpfs /tmp:rw,noexec,nosuid,nodev,size=64m \
        --label "io.tasi.execution=$deployment" --label "io.tasi.worker-image=$worker_id" \
        --label "io.tasi.network-policy=$network_policy" \
        --env "TASI_WORKER_IMAGE=$worker_id" --env "TASI_DEPLOYMENT_ID=$deployment" \
        "${online[@]}" "${runtime_env[@]}" "${dev_args[@]}" \
        --mount type=bind,src=/usr/bin/docker,dst=/usr/bin/docker,readonly \
        --mount type=bind,src=/var/run/docker.sock,dst=/var/run/docker.sock \
        --mount "$link_mount" \
        --mount "type=volume,src=$ledger,dst=/var/lib/tasi-execution" "$controller_id" >/dev/null
fi
# An old socket can remain on the controller volume after a restart.
for i in {1..75}; do
    if status=$(docker exec "$controller" python -I -B -c "
import json, socket
with socket.socket(socket.AF_UNIX) as channel:
    channel.settimeout(2)
    channel.connect(\"/run/tasi-execution/$socket\")
    channel.sendall((json.dumps({'type': 'isolation'}) + '\\n').encode())
    reply = json.loads(channel.makefile('rb').readline(4096))
    if reply.get('type') != 'result' or type(reply.get('result')) is not bool:
        raise SystemExit(1)
    print('ready' if reply['result'] else 'reachable; $mode sandbox unavailable')" 2>/dev/null); then
        echo "$controller $status"
        exit 0
    fi
    sleep 1
done
echo "Controller $controller did not respond. Check docker logs --tail 80 $controller." >&2
exit 1
