import gzip
import hashlib
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

import pytest
import yaml


ROOT = Path(__file__).resolve().parents[1]


def test_webui_upstream_zone_supports_64_kib_pages():
    template = (ROOT / "docker" / "nginx-webui.conf.template").read_text(encoding="utf-8")
    zone = re.search(r"^\s*zone\s+tasi_api\s+(\d+)([km]?);", template, re.MULTILINE | re.IGNORECASE)
    assert zone is not None
    size = int(zone[1]) * {"": 1, "k": 1024, "m": 1024**2}[zone[2].lower()]
    assert size >= 8 * 64 * 1024


@pytest.fixture
def package_bash():
    bash = shutil.which("bash")
    if os.name == "nt" and (git := shutil.which("git")):
        git_exec_path = subprocess.check_output([git, "--exec-path"], text=True).strip()
        git_bash = Path(git_exec_path).parents[2] / "bin" / "bash.exe"
        if git_bash.is_file():
            bash = str(git_bash)
    if not bash:
        pytest.skip("Bash is required for the offline package scripts")
    return bash


@pytest.fixture
def offline_package(tmp_path, package_bash):
    for filename in ("startup.sh", "install.sh", "shutdown.sh", "uninstall.sh", "package_docker.sh", "docker-compose.vm.yml"):
        shutil.copyfile(ROOT / "scripts" / "release" / filename, tmp_path / filename)
    (tmp_path / "package.env").write_text("APP_VERSION=fixture\n", encoding="utf-8")
    (tmp_path / ".env.example").write_text(
        "WEBUI_BIND_HOST=127.0.0.1\nTASI_ALLOW_REGISTRATION=false\nSANDBOX_DOCKER_ENABLED=false\n"
        "TASI_REQUIRE_VM=true\nTASI_ALLOW_LOCAL_EXECUTION=false\n", encoding="utf-8"
    )
    (tmp_path / "server cert.pem").write_text("test certificate", encoding="utf-8")
    (tmp_path / "server key.pem").write_text("test private key", encoding="utf-8")
    for name in ("node ca.pem", "client cert.pem", "client key.pem"):
        (tmp_path / name).write_text("test data only", encoding="utf-8")

    # Capture the exact argument boundaries in both startup paths without touching Docker.
    fake_docker = r'''
command() {
  if [ "$1 $2" = '-v docker-compose' ]; then return 1; fi
  builtin command "$@"
}
uname() {
  if [[ "$1" == -m && -n "${MOCK_UNAME_ARCH:-}" ]]; then
    printf '%s\n' "$MOCK_UNAME_ARCH"
  else
    command uname "$@"
  fi
}
function [ {
  if [[ "$1" == '!' && "$2" == -S && "$3" == /var/run/docker.sock ]]; then
    [[ "$MOCK_DOCKER_SOCKET" != yes ]]
    return
  fi
  builtin [ "$@"
}
docker() {
  printf 'docker' >> docker.log
  printf '\n<%s>' "$@" >> docker.log
  printf '\n%s\n' "${WEBUI_BIND_HOST:-}:${TASI_ALLOW_REGISTRATION:-}" >> docker.log
  printf 'mode=%s/%s\n' "${TASI_REQUIRE_VM:-}" "${TASI_ALLOW_LOCAL_EXECUTION:-}" >> docker.log
  printf 'aux=%s %s\n' "${MINERU_OPENAI_PORT:-}" "${VLLM_TTS_PORT:-}" >> docker.log
  if [[ -n "${SANDBOX_HOST_WORKSPACE_BASE:-}" ]]; then
    printf 'workspace=%s\n' "$SANDBOX_HOST_WORKSPACE_BASE" >> docker.log
  fi
  if [[ "$*" == *'-e TASI_DOCKER_USERS'* ]]; then
    printf 'docker_users=%s\n' "$(printenv TASI_DOCKER_USERS || echo unset)" >> docker.log
  fi
  if [[ "$*" == *'-e DEFAULT_ADMIN_PASSWORD'* && -v MOCK_ADMIN_PASSWORD ]]; then
    [[ "$(printenv DEFAULT_ADMIN_PASSWORD)" == "$MOCK_ADMIN_PASSWORD" && "$(printenv DEFAULT_ADMIN_USERNAME)" == admin ]] || return 82
  fi
  case "$1 $2" in
    'container inspect')
      if [[ "$4" == '{{.State.Running}}' ]]; then
        printf '%s\n' "${MOCK_OTHER_CONTROLLER_RUNNING:-false}"
      elif [[ "$4" == *io.tasi.worker-image* ]]; then
        printf 'sha256:%064d sha256:%064d %s\n' 1 2 "${MOCK_CONTAINER_PROFILE:-kata-v1}"
      else printf '%064d %s\n' 1 "${MOCK_CONTROLLER_OWNER:-}"; fi ;;
    'image inspect')
      if [[ "$3" == -f && "$4" == *io.tasi.isolation* ]]; then
        printf '%s\n' "${MOCK_CONTROLLER_PROFILE:-kata-v1}" "${MOCK_WORKER_PROFILE:-kata-v1}"
      elif [[ "$3" == -f && "$4" == *io.tasi.runc* ]]; then printf '%s\n' "${MOCK_RUNC_PROFILE:-1}" 1
      else [[ "$3" != "${MOCK_MISSING_IMAGE:-}" ]]; fi ;;
    'volume ls')
      if [[ "$4" == "label=io.tasi.execution=${MOCK_LEGACY_VOLUME_OWNER:-missing}" ]]; then
        printf '%s\n' tasi-execution-link tasi-execution-state
      fi ;;
    'ps -a')
      if [[ "${MOCK_UNINSTALL:-}" == yes ]]; then
        printf '%064d %s\n' 8 tasi-agents-1234567890abcdef-webui-loopback
        printf '%064d %s\n' 9 tasi-agents-1234567890abcdef-other
      fi ;;
    'ps -aq')
      if [[ "${MOCK_UNINSTALL:-}" == yes ]]; then
        case "$*" in
          *"label=io.tasi.execution=$MOCK_RUNC_DEPLOYMENT") printf '%064d\n' 3 ;;
          *label=io.tasi.worker.deployment=1234567890abcdef) printf '%064d\n' 4 ;;
          *"label=io.tasi.egress=$(printf '%064d' 4)") printf '%064d\n' 5 ;;
          *"ancestor=sha256:$(printf '%064d' 6)") printf '%064d\n' 7 ;;
        esac
      fi ;;
    'image ls')
      if [[ "${MOCK_UNINSTALL:-}" == yes ]]; then
        case "$*" in
          *reference=tasi-sandbox-worker-1234567890abcdef:*)
            printf '%s\n' tasi-sandbox-worker-1234567890abcdef:managed tasi-sandbox-worker-0000000000000000:foreign ;;
          *vllm-runtime:fixture) printf 'sha256:%064d\n' 6 ;;
          *'--quiet --no-trunc '*) printf 'sha256:%064d\n' 2 ;;
        esac
      fi ;;
    'network ls')
      if [[ "${MOCK_UNINSTALL:-}" == yes && "$*" == *name=^tasi-execution-egress-1234567890abcdef* &&
            "$*" == *label=io.tasi.execution=1234567890abcdef ]]; then
        printf '%064d\n' 10
      fi ;;
    'compose version') [ "$MOCK_COMPOSE" = yes ] ;;
    'run --rm')
      if [[ "$*" == *wire.admin* && -n "${MOCK_INVENTORY:-}" ]]; then
        "$TEST_PYTHON" -c "${!#}"
      elif [[ "$*" == *wire.admin* ]]; then
        [ "$MOCK_VM_IMAGE" = yes ] || return 1
        if [[ "${MOCK_ISOLATION_STATE:-ready}" == paused ]]; then return 78; fi
      elif [[ "$*" == *src.agent.vm.wire* ]]; then [ "$MOCK_VM_IMAGE" = yes ]
      else printf '%s\n' "$MOCK_NGINX_LISTEN"; fi ;;
  esac
}
source "./$MOCK_SCRIPT" "$@"
'''

    def start(*args, compose=True, tls_image=True, docker_socket=True, vm_image=True,
              script="startup.sh", overrides=None, terminal_input=None):
        env = dict(os.environ, MOCK_COMPOSE="yes" if compose else "no",
                   MOCK_NGINX_LISTEN="listen 8501 ssl;" if tls_image else "listen 8501;",
                   MOCK_SCRIPT=script, MOCK_VM_IMAGE="yes" if vm_image else "no",
                   TEST_PYTHON=Path(sys.executable).as_posix(),
                   MOCK_DOCKER_SOCKET="yes" if docker_socket else "no")
        for key in ("WEBUI_BIND_HOST", "WEBUI_TLS_CERT", "WEBUI_TLS_KEY", "TASI_ALLOW_REGISTRATION",
                    "TASI_REQUIRE_VM", "TASI_ALLOW_LOCAL_EXECUTION", "TASI_VM_HOST", "TASI_VM_PORT", "TASI_VM_USERS",
                    "TASI_VM_CA", "TASI_VM_CERT", "TASI_VM_KEY", "TASI_EXECUTION_BACKEND", "TASI_DOCKER_USERS",
                    "TASI_DEPLOYMENT_ID", "TASI_ONLINE_EXCLUDE", "DOCKER_SANDBOX_INCLUDED", "SANDBOX_DOCKER_ENABLED",
                    "DEFAULT_ADMIN_USERNAME", "DEFAULT_ADMIN_PASSWORD", "DEFAULT_ADMIN_PHONE",
                    "WORKSPACE_BASE_PATH", "API_PORT", "WEBUI_PORT",
                    "MINERU_OPENAI_PORT", "VLLM_EMBEDDING_PORT", "VLLM_RERANK_PORT",
                    "VLLM_IMAGE_EMBEDDING_PORT", "VLLM_ASR_PORT", "VLLM_TTS_PORT"):
            env.pop(key, None)
        env.update(overrides or {})
        stdin = subprocess.DEVNULL
        if terminal_input is not None:
            master, stdin = os.openpty()
            os.write(master, terminal_input.encode())
        try:
            result = subprocess.run(
                [package_bash, "-c", fake_docker, "test-startup", *args], cwd=tmp_path, env=env,
                stdin=stdin, capture_output=True, text=True, timeout=60,
            )
        finally:
            if terminal_input is not None:
                os.close(stdin)
                os.close(master)
        log = tmp_path / "docker.log"
        return result, log.read_text(encoding="utf-8") if log.exists() else ""

    return start


@pytest.mark.parametrize("compose", [True, False])
def test_startup_passes_https_bind_and_registration_options(offline_package, compose):
    result, log = offline_package(
        "--host", "0.0.0.0", "--tls-cert", "server cert.pem", "--tls-key", "server key.pem",
        "--allow-registration", "webui", compose=compose,
    )
    assert result.returncode == 0, result.stderr
    assert "0.0.0.0:true" in log
    assert 'server cert.pem",target=/run/tasi-webui/cert.pem,readonly>' in log
    assert 'server key.pem",target=/run/tasi-webui/key.pem,readonly>' in log
    if compose:
        assert "<docker-compose.webui-tls.yml>" in log
        assert "<--remove-orphans>\n<api>\n<webui>" in log
    else:
        assert "<0.0.0.0:8501:8501>" in log
        assert "<0.0.0.0:10706:10706>" in log
        assert "<TASI_ALLOW_REGISTRATION=true>" in log


@pytest.mark.parametrize(("args", "expected"), [
    ((), "0.0.0.0"),
    (("--host", "127.0.0.1"), "127.0.0.1"),
])
def test_deployment_webui_bind_overrides_old_default(tmp_path, offline_package, args, expected):
    with (tmp_path / "package.env").open("a", encoding="utf-8") as package:
        package.write("PACKAGE_WEBUI_BIND_HOST=0.0.0.0\n")
    result, log = offline_package(*args, "webui", compose=False)
    assert result.returncode == 0, result.stderr
    assert f"<{expected}:8501:8501>" in log
    assert "WEBUI_BIND_HOST=127.0.0.1" in (tmp_path / ".env").read_text(encoding="utf-8")


def test_install_persists_explicit_webui_host_over_package_default(tmp_path, offline_package):
    with (tmp_path / "package.env").open("a", encoding="utf-8") as package:
        package.write("PACKAGE_WEBUI_BIND_HOST=0.0.0.0\n")
    result, log = offline_package("--http", "--host", "127.0.0.1", "webui", script="install.sh", compose=False)
    assert result.returncode == 0, result.stderr
    assert "<127.0.0.1:8501:8501>" in log
    assert "PACKAGE_WEBUI_BIND_HOST=127.0.0.1\n" in (tmp_path / "package.env").read_text(encoding="utf-8")
    (tmp_path / "docker.log").write_text("")
    result, log = offline_package("webui", compose=False)
    assert result.returncode == 0, result.stderr
    assert "<127.0.0.1:8501:8501>" in log and "<0.0.0.0:8501:8501>" not in log


@pytest.mark.skipif(not hasattr(os, "openpty"), reason="needs a terminal")
@pytest.mark.parametrize("choice,tls", [
    ("1\n", False), ("\n", False), ("invalid\n2\nserver cert.pem\nserver key.pem\n", True),
])
def test_install_protocol_menu(tmp_path, offline_package, choice, tls):
    result, log = offline_package(script="install.sh", terminal_input=choice)
    assert result.returncode == 0, result.stderr
    assert "1) HTTP" in result.stderr and "2) HTTPS" in result.stderr
    assert ("<nginx>" in log) == tls
    assert ("server cert.pem" in (tmp_path / ".env").read_text()) == tls


@pytest.mark.parametrize("compose", [True, False])
def test_install_protocol_persists_across_startup(tmp_path, offline_package, compose):
    result, log = offline_package("--https", "--tls-cert", "server cert.pem",
                                  "--tls-key", "server key.pem", "--host", "0.0.0.0",
                                  compose=compose, script="install.sh")
    assert result.returncode == 0, result.stderr
    assert log.count("<nginx>\n<-T>") == 1
    env = (tmp_path / ".env").read_text()
    assert "WEBUI_BIND_HOST=0.0.0.0" in env and "test private key" not in env
    assert "TASI_COOKIE_SECURE=true" in env
    assert "server cert.pem" in env and "server key.pem" in env
    (tmp_path / "docker.log").write_text("")
    result, log = offline_package(compose=compose)
    assert result.returncode == 0, result.stderr
    assert "<nginx>\n<-T>" in log
    (tmp_path / "server key.pem").unlink()
    (tmp_path / "docker.log").write_text("")
    result, log = offline_package("--http", compose=compose, script="install.sh")
    assert result.returncode == 0, result.stderr
    env = (tmp_path / ".env").read_text()
    assert "WEBUI_TLS_CERT=\nWEBUI_TLS_KEY=\n" in env
    assert "TASI_COOKIE_SECURE=false" in env
    assert "server key.pem" not in env and "server cert.pem" not in env
    result, log = offline_package(compose=compose)
    assert result.returncode == 0, result.stderr
    assert "<nginx>" not in log and "webui-tls.yml" not in log and "WEBUI_TLS_ENABLED" not in log
    if not compose:
        assert "<TASI_COOKIE_SECURE=false>" in log


@pytest.mark.parametrize("options", [
    ("--https",), ("--http", "--https"), ("--http", "--tls-key", "server key.pem"),
    ("--tls-cert", "server cert.pem"), ("--tls-key", "server key.pem"), ("--http", "api"),
])
def test_install_invalid_webui_options_fail_before_load(offline_package, options):
    result, log = offline_package(*options, script="install.sh")
    assert result.returncode != 0 and not log


def test_install_rejects_mismatched_certificate_without_saving(tmp_path, offline_package):
    result, log = offline_package("--tls-cert", "server cert.pem", "--tls-key", "server key.pem",
                                  script="install.sh", tls_image=False)
    assert result.returncode != 0 and "<nginx>" in log
    assert "WEBUI_TLS_KEY" not in (tmp_path / ".env").read_text()
    assert "<up>" not in log and "<-d>" not in log


def test_invalid_tls_configuration_is_rejected_before_service_start(offline_package):
    result, log = offline_package("--tls-cert", "server cert.pem", "webui")
    assert result.returncode != 0
    assert "private key files" in result.stderr
    assert log == ""

    result, log = offline_package("--tls-cert", "server cert.pem", "--tls-key", "server key.pem", "webui", tls_image=False)
    assert result.returncode != 0
    assert "does not support HTTPS" in result.stderr
    assert "<nginx>\n<-T>" in log
    assert "<up>" not in log and "<-d>" not in log


@pytest.mark.parametrize("compose", [True, False])
def test_startup_enables_docker_sandbox_for_api(offline_package, compose):
    result, log = offline_package("--local-dev", "--docker-sandbox", "api", compose=compose)
    assert result.returncode == 0, result.stderr
    assert "workspace=" in log and "/workspace\n" in log
    assert "mode=false/true" in log
    if compose:
        assert "<docker-compose.sandbox.yml>" in log
    else:
        assert "<TASI_REQUIRE_VM=false>" in log and "<TASI_ALLOW_LOCAL_EXECUTION=true>" in log
        assert "<TASI_SANDBOX_REQUIRE_ISOLATION=true>" in log
        assert "<type=bind,source=/var/run/docker.sock,target=/var/run/docker.sock>" in log


def test_startup_reports_an_unavailable_docker_socket(offline_package):
    result, log = offline_package("--docker-sandbox", "--local-dev", "api", docker_socket=False)
    assert result.returncode != 0
    assert "/var/run/docker.sock" in result.stderr
    assert "<up>" not in log and "<-d>" not in log


DOCKER_BACKEND = {"TASI_EXECUTION_BACKEND": "docker", "TASI_REQUIRE_VM": "false"}
EXECUTION_LINK = "<type=volume,src=tasi-execution-link,dst=/run/tasi-execution,readonly>"


@pytest.mark.parametrize("users, script", [
    (None, "startup.sh"), ("*", "install.sh"), ("alice,bob@example.org", "startup.sh"),
])
def test_docker_backend_uses_only_the_broker_volume_on_api(offline_package, tmp_path, users, script):
    (tmp_path / ".env").write_text("TASI_EXECUTION_BACKEND=docker\nTASI_REQUIRE_VM=false\nWEBUI_BIND_HOST=0.0.0.0\n"
                                    + (f"TASI_DOCKER_USERS='{users}'\n" if users else ""), encoding="utf-8")
    result, log = offline_package("webui", script=script, docker_socket=False)
    assert result.returncode == 0, result.stderr
    assert "<compose>" not in log and "docker.sock" not in log and "DOCKER_HOST" not in log
    preflight, api, webui = log.split("<-d>")
    assert "<--network>\n<none>" in preflight and "<--entrypoint>\n<python>" in preflight
    assert "vm.required() and vm.docker_execution()" in preflight
    assert "/run/tasi-execution/kata-v1.sock" in preflight
    assert 'wire.admin("instances")' in preflight
    for part in (preflight, api):
        assert part.count(EXECUTION_LINK) == 1 and "<tasi-agents/api:fixture>" in part
        assert "<TASI_REQUIRE_VM=false>" in part and "<TASI_ALLOW_LOCAL_EXECUTION=false>" in part
        assert "<TASI_EXECUTION_BACKEND=docker>" in part and "<-e>\n<TASI_DOCKER_USERS>" in part
        assert f"docker_users={users or ''}\n" in part
    assert "tasi-execution" not in webui and "TASI_DOCKER_USERS" not in webui
    assert "<0.0.0.0:8501:8501>" in webui and "<0.0.0.0:10706:10706>" in api


@pytest.mark.parametrize("profile", ["MOCK_CONTAINER_PROFILE", "MOCK_CONTROLLER_PROFILE", "MOCK_WORKER_PROFILE"])
def test_external_controller_requires_kata_images_before_replacement(offline_package, profile):
    result, log = offline_package("webui", overrides={**DOCKER_BACKEND, profile: "legacy"})
    assert result.returncode != 0 and "kata-v1" in result.stderr
    assert "wire.admin" not in log and "<rm>" not in log and "<-d>" not in log


@pytest.mark.parametrize("exists, legacy, egress", [
    (False, "", ""), (True, "", ""), (False, "controller", ""), (False, "worker", ""),
    (True, "controller", ""), (True, "worker", ""), (True, "container", ""),
    (False, "", "192.0.2.0/24"), (True, "network", "192.0.2.0/24"),
])
@pytest.mark.parametrize("mode", ["", "--scoped"])
def test_controller_launcher_validates_images_before_new_or_reused_container(
        tmp_path, package_bash, exists, legacy, egress, mode):
    shutil.copyfile(ROOT / "scripts/release/start_execution_controller.sh", tmp_path / "controller.sh")
    fake = r'''
test() {
  if [[ "$*" == "-S /var/run/docker.sock" || "$*" == "-x /usr/bin/docker" ]]; then return 0; fi
  builtin test "$@"
}
sleep() { exit 1; }
hostname() { echo "192.0.2.23 2001:db8::23 127.0.0.1 10.2.3.4"; }
profile() { if [[ "$LEGACY" == "$1" ]]; then echo old; else echo kata-v1; fi; }
worker_id=$(printf 'sha256:%064d' 1)
controller_id=$(printf 'sha256:%064d' 2)
docker() {
  echo "$*" >> docker.log
  case "$1 $2" in
    'image inspect')
      case "$4" in
        '{{.Id}}') if [[ "$5" == *worker* ]]; then echo "$worker_id"; else echo "$controller_id"; fi ;;
        *io.tasi.session-worker*) echo 1 ;;
        *io.tasi.isolation*)
          if [[ "$5" == "$worker_id" ]]; then profile worker
          elif [[ "$5" == "$controller_id" ]]; then profile controller
          else return 1; fi ;;
      esac ;;
    'volume inspect') echo "$deployment" ;;
    'container inspect') [[ "$EXISTS" == yes ]] ;;
    'inspect -f')
      case "$3" in
        '{{.Image}}') echo "$controller_id" ;;
        *io.tasi.isolation*) profile container ;;
        *io.tasi.execution*) echo "$deployment" ;;
        *io.tasi.worker-image*) echo "$worker_id" ;;
        *io.tasi.network-policy*) echo '<no value>' ;;
        '{{.State.Running}}') echo false ;;
      esac ;;
    'run -d'|start\ tasi-execution-controller*) return 0 ;;
    exec\ tasi-execution-controller*) [[ "$*" == *'channel.connect("/run/tasi-execution/kata-v1.sock")'* ]] && echo ready ;;
    *) return 1 ;;
  esac
}
source ./controller.sh fixture 1234567890abcdef "$MODE"
'''
    env = {**os.environ, "EXISTS": "yes" if exists else "no", "LEGACY": legacy, "MODE": mode}
    env.pop("TASI_ONLINE_EXCLUDE", None)
    if egress:
        env["TASI_ONLINE_EXCLUDE"] = egress
    result = subprocess.run([package_bash, "-c", fake], cwd=tmp_path, capture_output=True, text=True,
                            timeout=15, env=env)
    log = (tmp_path / "docker.log").read_text(encoding="utf-8")
    if legacy:
        assert result.returncode != 0 and "run -d" not in log and "start tasi-" not in log
        if legacy not in {"container", "network"}:
            assert "volume inspect" not in log
        if legacy == "network":
            assert "Network configuration differs" in result.stderr
    else:
        assert result.returncode == 0, result.stderr
        suffix = "-1234567890abcdef" if mode == "--scoped" else ""
        assert (f"start tasi-execution-controller{suffix}" if exists else "run -d") in log
        assert f"volume inspect tasi-execution-link{suffix}\n" in log
        assert f"volume inspect tasi-execution-state{suffix}\n" in log
        assert "/run/tasi-execution/kata-v1.sock" in log
        if not exists:
            assert "--env TASI_HOST_IPV4=192.0.2.23,10.2.3.4" in log
            assert "--label io.tasi.network-policy=" in log
            assert ("--env TASI_ONLINE_EXCLUDE=" in log) == bool(egress)
            if egress:
                assert f"--env TASI_ONLINE_EXCLUDE={egress}" in log


@pytest.mark.parametrize("inventory, allowed", [
    ('{"isolation_ready": true}', True), ('{"isolation_ready": false}', True),
    ('{"instances": []}', False), ('{"isolation_ready": "false"}', False),
    ('{"isolation_ready": 0}', False), ('null', False),
])
def test_docker_preflight_allows_paused_tools_but_rejects_legacy_controller(
        offline_package, tmp_path, inventory, allowed):
    # Run the actual Python preflight against a local stand-in for the API image.
    module = tmp_path / "src" / "agent"
    module.mkdir(parents=True)
    (module.parent / "__init__.py").touch()
    (module / "__init__.py").touch()
    (module / "vm.py").write_text(
        'import json, os, types\n'
        'CONTROLLER_SOCKET = "/run/tasi-execution/kata-v1.sock"\n'
        'def required(): return True\n'
        'def docker_execution(): return True\n'
        'def admin(op):\n'
        '    assert op == "instances"\n'
        '    return json.loads(os.environ["MOCK_INVENTORY"])\n'
        'wire = types.SimpleNamespace(admin=admin)\n', encoding="utf-8")
    result, log = offline_package("webui", overrides={**DOCKER_BACKEND, "MOCK_INVENTORY": inventory})
    assert (result.returncode == 0) == allowed, result.stderr
    if allowed:
        assert log.count("<-d>") == 2
        assert ("Tools are paused" in result.stderr) == ("false" in inventory)
    else:
        assert "Docker execution preflight failed" in result.stderr
        assert "<rm>" not in log and "<-d>" not in log


def test_docker_backend_can_clear_file_grant_and_fails_before_replacement(offline_package, tmp_path):
    (tmp_path / ".env").write_text("TASI_DOCKER_USERS=*\n", encoding="utf-8")
    result, log = offline_package("api", overrides={**DOCKER_BACKEND, "TASI_DOCKER_USERS": ""}, vm_image=False)
    assert result.returncode != 0 and "Docker execution preflight failed" in result.stderr
    assert "docker_users=\n" in log and EXECUTION_LINK in log
    assert "<rm>" not in log and "<-d>" not in log and "<compose>" not in log


def test_docker_backend_normalization_cannot_enable_direct_socket(offline_package):
    result, log = offline_package("--local-dev", "--docker-sandbox", "api",
                                  overrides={"TASI_EXECUTION_BACKEND": " Docker "})
    assert result.returncode != 0 and "SANDBOX_DOCKER_ENABLED=false" in result.stderr
    assert not log


@pytest.mark.parametrize("overrides", [
    {"TASI_REQUIRE_VM": "true"}, {"TASI_ALLOW_LOCAL_EXECUTION": "true"}, {"SANDBOX_DOCKER_ENABLED": "true"},
    {"TASI_VM_USERS": "alice"}, {"TASI_VM_PORT": "9743"}, {"TASI_VM_CA": "node ca.pem"},
    {"TASI_DOCKER_USERS": "alice,*"}, {"TASI_DOCKER_USERS": "*,bob"}, {"TASI_DOCKER_USERS": "alice, ,bob"},
])
def test_docker_backend_rejects_incompatible_settings(offline_package, overrides):
    result, log = offline_package("api", overrides={**DOCKER_BACKEND, **overrides})
    assert result.returncode != 0 and not log


@pytest.mark.parametrize("script, command", [("shutdown.sh", "<stop>"), ("uninstall.sh", "<rm>")])
def test_docker_backend_shutdown_uses_cli_too(offline_package, tmp_path, script, command):
    (tmp_path / ".env").write_text("", encoding="utf-8")
    result, log = offline_package(script=script, overrides=DOCKER_BACKEND)
    assert result.returncode == 0, result.stderr
    assert command in log and "<tasi-agents-api>" in log
    assert "<compose>" not in log and "tasi-execution-link" not in log


@pytest.fixture
def docker_bundle(tmp_path, offline_package):
    (tmp_path / "package.env").write_text("APP_VERSION=fixture\nDOCKER_SANDBOX_INCLUDED=true\n", encoding="utf-8")
    (tmp_path / ".env.example").write_text(
        "TASI_REQUIRE_VM=false\nTASI_ALLOW_LOCAL_EXECUTION=false\nSANDBOX_DOCKER_ENABLED=false\n"
        "TASI_EXECUTION_BACKEND=docker\nTASI_DOCKER_USERS=*\n", encoding="utf-8")
    (tmp_path / "start_execution_controller.sh").write_text(
        "printf 'controller %s %s\\n' \"$1\" \"$2\" >> docker.log\n"
        "printf 'controller-mode %s\\n' \"${3:-legacy}\" >> docker.log\n"
        'printf "controller-egress %s\\n" "${TASI_ONLINE_EXCLUDE:-}" >> docker.log\n'
        '[[ "${MOCK_CONTROLLER_FAIL:-}" != yes ]]\n', encoding="utf-8", newline="\n")
    return offline_package


@pytest.mark.parametrize("override, expected", [
    (None, "192.0.2.0/24"), ("198.51.100.0/24", "198.51.100.0/24"), ("", ""),
])
def test_startup_passes_saved_egress_exclusions_to_controller(tmp_path, docker_bundle, override, expected):
    with (tmp_path / "package.env").open("a") as package:
        package.write("TASI_ONLINE_EXCLUDE=192.0.2.0/24\n")
    overrides = {} if override is None else {"TASI_ONLINE_EXCLUDE": override}
    result, log = docker_bundle("webui", overrides=overrides)
    assert result.returncode == 0, result.stderr
    assert f"controller-egress {expected}\n" in log


@pytest.mark.skipif(os.name != "posix", reason="Linux offline media")
@pytest.mark.parametrize("machine,arch,other", [("x86_64", "amd64", "aarch64"), ("aarch64", "arm64", "x86_64")])
def test_offline_install_checks_before_loading_and_seeds_before_start(tmp_path, docker_bundle, machine, arch, other):
    with (tmp_path / "package.env").open("a") as f:
        f.write("OFFLINE_SANDBOX_INCLUDED=true\n")
    (tmp_path / "install_kata.sh").write_text('echo "kata $*" >> docker.log\n')
    (tmp_path / "offline_sandbox.py").write_text("# seed\n")
    archive = tmp_path / f"kata-go-static-4.4.0-{arch}.tar.zst"
    archive.write_bytes(b"fixture")
    checksum = hashlib.sha256(archive.read_bytes()).hexdigest()
    (tmp_path / "SHA256SUMS").write_text(f"{checksum}  {archive.name}\n")
    archive.write_bytes(b"tampered")
    result, log = docker_bundle("webui", script="install.sh", overrides={"MOCK_UNAME_ARCH": machine})
    assert result.returncode != 0 and not log
    archive.write_bytes(b"fixture")
    result, log = docker_bundle("webui", script="install.sh", overrides={"MOCK_UNAME_ARCH": other})
    assert result.returncode != 0 and "bundled Kata archive" in result.stderr and not log
    result, log = docker_bundle("webui", script="install.sh", overrides={
        "MOCK_UNAME_ARCH": machine, "MOCK_ISOLATION_STATE": "paused",
    })
    assert result.returncode != 0 and "bash ./install_kata.sh --check" in result.stderr
    assert "stopped before importing" in result.stderr and "Chat and read-only search remain available" not in result.stderr
    assert "<seed>" not in log and "<-d>" not in log
    (tmp_path / "docker.log").write_text("")
    result, log = docker_bundle("--http", "webui", script="install.sh", overrides={"MOCK_UNAME_ARCH": machine})
    assert result.returncode == 0, result.stderr
    assert ("kata --check" in log or f"kata --archive ./{archive.name} --tasi-profile" in log)
    assert (log.index("<load>") < log.index("kata --") < log.index("controller fixture")
            < log.index('wire.admin("instances")') < log.index("<seed>") < log.index("<rm>"))
    assert "docker.sock" not in log and "<TASI_COOKIE_SECURE=false>" in log
    (tmp_path / "docker.log").write_text("")
    result, log = docker_bundle("webui")
    assert result.returncode == 0 and "<seed>" not in log and "kata --" not in log


def test_explicit_docker_mode_uses_separate_controller_and_persists(tmp_path, docker_bundle):
    (tmp_path / ".execution-deployment-id").write_text("0123456789abcdef\n", encoding="utf-8")
    identity = hashlib.sha256(b"tasi-runc:0123456789abcdef").hexdigest()[:16]
    result, log = docker_bundle("--sandbox", "docker", "webui", script="install.sh")
    assert result.returncode == 0, result.stderr
    assert f"controller fixture {identity}" in log
    assert f"tasi-execution-link-{identity},dst=/run/tasi-execution,readonly" in log
    assert "<TASI_DOCKER_RUNTIME=docker>" in log and "docker.sock" not in log
    assert "<0.0.0.0:10706:10706>" in log and "<0.0.0.0:8501:8501>" in log
    assert "WebUI: http://0.0.0.0:8501" in result.stdout
    (tmp_path / "docker.log").write_text("")
    result, log = docker_bundle("webui")
    assert result.returncode == 0, result.stderr
    assert f"controller fixture {identity}" in log
    assert "TASI_DOCKER_RUNTIME=docker\n" in (tmp_path / ".env").read_text()
    result, _ = docker_bundle("--sandbox", "kata", "api", overrides={"MOCK_OTHER_CONTROLLER_RUNNING": "true"})
    assert result.returncode != 0 and "shutdown.sh before switching" in result.stderr
    assert "TASI_DOCKER_RUNTIME=docker\n" in (tmp_path / ".env").read_text()


def test_runc_skips_kata_host_install_and_still_bootstraps(tmp_path, docker_bundle):
    with (tmp_path / "package.env").open("a") as f:
        f.write("OFFLINE_SANDBOX_INCLUDED=true\n")
    archive = tmp_path / "kata-go-static-4.4.0-arm64.tar.zst"
    archive.write_bytes(b"fixture")
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    (tmp_path / "SHA256SUMS").write_text(f"{digest}  {archive.name}\n")
    (tmp_path / "offline_sandbox.py").write_text("# seed\n")
    (tmp_path / "install_kata.sh").write_text("exit 99\n")
    password = "'fixture#=$literal'"
    (tmp_path / ".env").write_text(f'DEFAULT_ADMIN_PASSWORD="{password}"\n', encoding="utf-8")
    result, log = docker_bundle("--sandbox", "docker", "webui", script="install.sh",
                                overrides={"MOCK_UNAME_ARCH": "aarch64", "MOCK_ADMIN_PASSWORD": password})
    assert result.returncode == 0, result.stderr
    assert "<seed>" in log and log.count("<-e>\n<DEFAULT_ADMIN_PASSWORD>") == 2
    assert password not in log and password not in result.stdout + result.stderr
    (tmp_path / "docker.log").write_text("")
    result, log = docker_bundle("webui", overrides={"MOCK_ADMIN_PASSWORD": password})
    assert result.returncode == 0 and "<seed>" not in log
    assert "<-e>\n<DEFAULT_ADMIN_PASSWORD>" in log and password not in log


def test_bundled_controller_loads_before_preflight_and_reuses_id(tmp_path, docker_bundle):
    installer = tmp_path / "install_kata.sh"
    installer.write_text("#!/bin/bash\ntouch kata-invoked\nexit 1\n", encoding="utf-8", newline="\n")
    installer.chmod(0o755)
    result, log = docker_bundle("webui", script="install.sh")
    assert result.returncode == 0, result.stderr
    saved = tmp_path / ".execution-deployment-id"
    deployment = saved.read_text().strip()
    assert re.fullmatch("[0-9a-f]{16}", deployment)
    if os.name == "posix":
        assert saved.stat().st_mode & 0o077 == 0
    marker = f"controller fixture {deployment}\n"
    assert (log.index("<load>\n<-i>\n<images/tasi-agents-images.tar>") < log.index(marker)
            < log.index('wire.admin("instances")') < log.index("<rm>") < log.index("<-d>"))
    link = f"<type=volume,src=tasi-execution-link-{deployment},dst=/run/tasi-execution,readonly>"
    assert log.count("docker_users=*\n") == log.count(link) == 2
    assert "docker.sock" not in log and "<compose>" not in log
    result, log = docker_bundle("api", overrides={"TASI_DOCKER_USERS": ""})
    assert result.returncode == 0, result.stderr
    assert log.count(marker) == 2 and log.count("docker_users=\n") == 2
    assert not (tmp_path / "kata-invoked").exists()


def test_fresh_extraction_uses_its_own_resources_alongside_an_old_deployment(tmp_path, docker_bundle):
    owner = "ea7b301e2c119455"
    volumes = {"MOCK_LEGACY_VOLUME_OWNER": owner}
    saved = tmp_path / ".execution-deployment-id"
    workspace = tmp_path / "workspace"
    workspace.mkdir()
    history = workspace / "history"
    history.write_text("existing history")

    result, log = docker_bundle("--reuse-workspace", "webui", script="install.sh", overrides=volumes)
    assert result.returncode == 0, result.stderr
    deployment = saved.read_text().strip()
    assert deployment != owner and f"controller fixture {deployment}" in log and "controller-mode --scoped" in log
    assert f"<tasi-execution-controller-{deployment}>" in log and EXECUTION_LINK not in log
    assert f"<tasi-agents-{deployment}-api>" in log and f"<tasi-agents-{deployment}-webui>" in log
    assert f"<tasi-agents-{deployment}_default>" in log and "<tasi-agents-api>" not in log
    assert history.read_text() == "existing history"


def test_upgrading_the_owner_of_legacy_volumes_keeps_its_existing_names(tmp_path, docker_bundle):
    owner = "ea7b301e2c119455"
    (tmp_path / ".execution-deployment-id").write_text(owner + "\n")
    result, log = docker_bundle("--reuse-workspace", "api", script="install.sh",
                                overrides={"MOCK_LEGACY_VOLUME_OWNER": owner})
    assert result.returncode == 0, result.stderr
    assert f"controller fixture {owner}" in log and "controller-mode legacy" in log
    assert EXECUTION_LINK in log and "<tasi-agents-api>" in log


@pytest.mark.parametrize("env_text, expected", [
    ("TASI_DOCKER_USERS=alice,bob\n", "docker_users=alice,bob\n"),
    ("TASI_DOCKER_USERS=\n", "docker_users=\n"),
    ("TASI_EXECUTION_BACKEND=docker\nTASI_REQUIRE_VM=false\n", "docker_users=\n"),
    ("TASI_REQUIRE_VM=true\n", "mode=true/false"),
    ("TASI_REQUIRE_VM=false\nTASI_ALLOW_LOCAL_EXECUTION=true\n", "mode=false/true"),
])
def test_docker_bundle_preserves_admin_selection(tmp_path, docker_bundle, env_text, expected):
    (tmp_path / ".env").write_text(env_text, encoding="utf-8")
    result, log = docker_bundle("api")
    assert result.returncode == 0, result.stderr
    assert expected in log and "docker_users=*\n" not in log
    assert ("controller fixture" in log) == expected.startswith("docker_users=")


@pytest.mark.parametrize("flags, env", [(("--vm-sandbox",), {}), ((), {"TASI_REQUIRE_VM": "true"})])
def test_docker_bundle_vm_override_never_starts_controller(docker_bundle, flags, env):
    result, log = docker_bundle(*flags, "api", overrides=env)
    assert result.returncode == 0, result.stderr
    assert "mode=true/false" in log and "controller fixture" not in log and EXECUTION_LINK not in log


@pytest.mark.parametrize("flags, env, expected", [
    ((), {"MOCK_CONTROLLER_FAIL": "yes"}, "controller startup failed"),
    ((), {"TASI_DEPLOYMENT_ID": "invalid"}, "16 lowercase hexadecimal"),
    (("--skip-image-load",), {"MOCK_MISSING_IMAGE": "tasi-agents/execution-worker:fixture"},
     "Missing local Docker image"),
])
def test_bundled_controller_rejects_missing_or_failed_dependencies(docker_bundle, flags, env, expected):
    result, log = docker_bundle(*flags, "api", script="install.sh", overrides=env)
    assert result.returncode != 0 and expected in result.stderr
    assert "<rm>" not in log and "<-d>" not in log and "wire.admin" not in log
    if flags:
        assert "<tasi-agents/execution-controller:fixture>" in log
        assert "<load>" not in log and "controller fixture" not in log


def test_controller_deployment_id_cannot_change_on_restart(tmp_path, docker_bundle):
    original = "1234567890abcdef"
    result, log = docker_bundle("api", overrides={"TASI_DEPLOYMENT_ID": original})
    assert result.returncode == 0 and f"controller fixture {original}" in log
    result, updated = docker_bundle("api", overrides={"TASI_DEPLOYMENT_ID": "0000000000000001"})
    assert result.returncode != 0 and "conflicting" in result.stderr
    assert updated == log and (tmp_path / ".execution-deployment-id").read_text().strip() == original


@pytest.mark.parametrize("script, args, owner_matches, stop, remove", [
    ("shutdown.sh", ("webui",), True, False, False),
    ("shutdown.sh", (), True, True, False),
    ("uninstall.sh", (), True, True, True),
    ("uninstall.sh", (), False, False, False),
])
def test_bundled_controller_stop_only_own_deployment(tmp_path, docker_bundle, script, args, owner_matches, stop, remove):
    deployment = "1234567890abcdef"
    (tmp_path / ".execution-deployment-id").write_text(deployment + "\n", encoding="utf-8")
    result, log = docker_bundle(*args, script=script, overrides={
        "MOCK_CONTROLLER_OWNER": deployment if owner_matches else "0000000000000000"})
    assert (result.returncode == 0) == owner_matches, result.stderr
    assert (f"<stop>\n<--time>\n<60>\n<{1:064d}>" in log) == stop
    assert (f"<rm>\n<{1:064d}>" in log) == remove
    assert "<volume>\n<rm>" not in log and "controller fixture" not in log
    assert "<tasi-agents-api>" not in log and "<tasi-execution-controller>" not in log


@pytest.mark.parametrize("args, remove_containers, remove_images", [
    ((), True, True),
    (("--type", "all"), True, True),
    (("--type", "containers"), True, False),
    (("--type=images",), False, True),
])
def test_uninstall_removes_scoped_containers_and_unused_images(
        tmp_path, docker_bundle, args, remove_containers, remove_images):
    deployment = "1234567890abcdef"
    runc = hashlib.sha256(f"tasi-runc:{deployment}".encode()).hexdigest()[:16]
    (tmp_path / ".execution-deployment-id").write_text(deployment + "\n", encoding="utf-8")
    images = tmp_path / "images"
    images.mkdir()
    (images / "tasi-agents-images.list").write_text("tasi-agents/api:fixture\nvllm-runtime:fixture\n", encoding="utf-8")
    workspace = tmp_path / "workspace"
    workspace.mkdir()
    (workspace / "keep").write_text("data", encoding="utf-8")
    result, log = docker_bundle(*args, script="uninstall.sh", overrides={
        "MOCK_CONTROLLER_OWNER": deployment, "MOCK_UNINSTALL": "yes", "MOCK_RUNC_DEPLOYMENT": runc,
    })
    assert result.returncode == 0, result.stderr
    assert (f"<rm>\n<{3:064d}>" in log) == remove_containers
    for removed in (4, 5, 8):
        assert (f"<rm>\n<-f>\n<{removed:064d}>" in log) == remove_containers
    assert (f"<network>\n<rm>\n<{10:064d}>" in log) == remove_containers
    assert f"<rm>\n<-f>\n<{9:064d}>" not in log
    assert ("<rm>\n<--no-prune>\n<tasi-agents/api:fixture>" in log) == remove_images
    assert (f"<rm>\n<--no-prune>\n<tasi-sandbox-worker-{deployment}:managed>" in log) == remove_images
    assert "<rm>\n<--no-prune>\n<vllm-runtime:fixture>" not in log
    assert ("Keeping image still used by a container: vllm-runtime:fixture" in result.stdout) == remove_images
    if not remove_containers:
        assert "<stop>" not in log and "<network>\n<rm>" not in log
        assert "<compose>" not in log and "<rm>\n<-f>" not in log
    if not remove_images:
        assert "<image>\n<ls>" not in log
    assert "<tasi-sandbox-worker-0000000000000000:foreign>" not in log
    assert "<prune>" not in log and "<volume>\n<rm>" not in log
    assert (workspace / "keep").read_text() == "data"


@pytest.mark.parametrize("args, error", [
    (("--help",), ""),
    (("--type",), "--type requires"),
    (("--type", "volumes"), "Invalid cleanup type"),
])
def test_uninstall_option_errors_and_help_do_not_use_docker(tmp_path, offline_package, args, error):
    (tmp_path / "package.env").unlink()
    result, log = offline_package(*args, script="uninstall.sh")
    assert not log
    if error:
        assert result.returncode == 1 and error in result.stderr
    else:
        assert result.returncode == 0
        assert "[--type containers|images|all]" in result.stdout
        assert "--type all" in result.stdout and "(default)" in result.stdout


VM_TLS_FLAGS = ("--vm-ca", "node ca.pem", "--vm-cert", "client cert.pem", "--vm-key", "client key.pem")
VM_FLAGS = ("--vm-host", "node.example.test", *VM_TLS_FLAGS)


@pytest.mark.parametrize("compose, script, flags", [
    (True, "startup.sh", ()), (False, "install.sh", ("--vm-sandbox",)),
])
def test_no_node_starts_tool_free_chat_by_default(offline_package, compose, script, flags):
    result, log = offline_package(*flags, "webui", compose=compose, script=script, docker_socket=False)
    assert result.returncode == 0, result.stderr
    assert "tool-free chat" in result.stdout
    assert "mode=true/false" in log and "not required()" in log
    assert "docker.sock" not in log and "/run/tasi-vm" not in log
    assert "docker-compose.vm.yml" not in log and "docker-compose.sandbox.yml" not in log
    if compose:
        assert "<--remove-orphans>\n<api>\n<webui>" in log
    else:
        api = log.split("<-d>", 1)[1]
        assert "<TASI_REQUIRE_VM=true>" in api and "<TASI_ALLOW_LOCAL_EXECUTION=false>" in api
        assert "<TASI_VM_USERS=>" in api and "<TASI_VM_HOST=>" in api


@pytest.mark.parametrize("name", ["docker-compose.yml", "docker-compose.package.yml"])
def test_compose_enforces_vm_defaults(name):
    config = yaml.safe_load((ROOT / "docker" / name).read_text(encoding="utf-8"))
    api = config["services"]["api"]
    assert api["environment"]["TASI_REQUIRE_VM"] == "${TASI_REQUIRE_VM:-true}"
    assert api["environment"]["TASI_ALLOW_LOCAL_EXECUTION"] == "${TASI_ALLOW_LOCAL_EXECUTION:-false}"
    assert all("docker.sock" not in mount for mount in api["volumes"])
    expected = "127.0.0.1:" if name == "docker-compose.yml" else "${API_BIND_HOST:-0.0.0.0}:"
    assert all(endpoint.startswith(expected) for endpoint in api["ports"])


@pytest.mark.parametrize("compose, script, flags, overrides", [
    (True, "install.sh", ("--local-dev",), {}),
    (False, "startup.sh", (), {"TASI_REQUIRE_VM": "false", "TASI_ALLOW_LOCAL_EXECUTION": "true"}),
])
def test_explicit_local_development_on_loopback(offline_package, tmp_path, compose, script, flags, overrides):
    with (tmp_path / "package.env").open("a", encoding="utf-8") as package:
        package.write("PACKAGE_WEBUI_BIND_HOST=0.0.0.0\n")
    result, log = offline_package(*flags, "webui", "mineru", "vllm-tts",
                                  script=script, compose=compose, overrides=overrides)
    assert result.returncode == 0, result.stderr
    assert "mode=false/true" in log and "127.0.0.1:" in log
    assert "aux=127.0.0.1:30000 127.0.0.1:30013" in log
    assert "docker.sock" not in log and "docker-compose.sandbox.yml" not in log
    assert "tls_context()" not in log
    if not compose:
        assert "<TASI_REQUIRE_VM=false>" in log and "<TASI_ALLOW_LOCAL_EXECUTION=true>" in log
        assert "<127.0.0.1:8501:8501>" in log and "<127.0.0.1:10706:10706>" in log
        assert "<127.0.0.1:30000:30000>" in log and "<127.0.0.1:30013:8000>" in log


@pytest.mark.parametrize("compose, script", [(True, "startup.sh"), (False, "install.sh")])
def test_vm_api_mtls_only_on_api(offline_package, tmp_path, compose, script):
    result, log = offline_package(
        "--vm-sandbox", *VM_FLAGS, "--vm-users", "alice,bob", "--vm-port", "9843",
        "webui", overrides={"WEBUI_TLS_CERT": "server cert.pem", "WEBUI_TLS_KEY": "server key.pem"},
        docker_socket=False, compose=compose, script=script,
    )
    assert result.returncode == 0, result.stderr
    assert "/var/run/docker.sock" not in log and "docker-compose.sandbox.yml" not in log
    assert "<--network>\n<none>" in log and "tls_context()" in log
    assert "<TASI_REQUIRE_VM=true>" in log and "<TASI_VM_USERS=alice,bob>" in log
    assert "<TASI_ALLOW_LOCAL_EXECUTION=false>" in log
    assert "<TASI_VM_HOST=node.example.test>" in log and "<TASI_VM_PORT=9843>" in log
    for name, dest in (("node ca.pem", "node-ca.pem"), ("client cert.pem", "client.pem"),
                       ("client key.pem", "client-key.pem")):
        assert f'{name}",target=/run/tasi-vm/{dest},readonly>' in log
    if compose:
        assert "<docker-compose.vm.yml>" in log and "<docker-compose.webui-tls.yml>" in log
        config = yaml.safe_load((tmp_path / "docker-compose.vm.yml").read_text(encoding="utf-8"))
        assert list(config["services"]) == ["api"]
        api = config["services"]["api"]
        assert api["environment"]["TASI_REQUIRE_VM"] == "true"
        assert api["environment"]["TASI_ALLOW_LOCAL_EXECUTION"] == "false"
        assert len(api["volumes"]) == 3
        for mount in api["volumes"]:
            assert mount["read_only"] and mount["type"] == "bind"
            assert mount["target"] in api["environment"].values()
    else:
        assert "<TASI_REQUIRE_VM=true>" in log.split("<-d>", 1)[1]
        assert "/run/tasi-vm/" not in log.split("<-d>")[-1]


def test_vm_uses_env_defaults_and_no_implicit_users(offline_package, tmp_path):
    (tmp_path / ".env").write_text(
        "TASI_REQUIRE_VM=TRUE\nTASI_VM_HOST=node.test\nTASI_VM_CA=node ca.pem\n"
        "TASI_VM_CERT=client cert.pem\nTASI_VM_KEY=client key.pem\n", encoding="utf-8")
    result, log = offline_package("api", compose=False, docker_socket=False)
    assert result.returncode == 0, result.stderr
    assert "<TASI_VM_USERS=>" in log and "<TASI_VM_PORT=9743>" in log
    assert "<TASI_VM_HOST=node.test>" in log
    assert "/var/run/docker.sock" not in log


@pytest.mark.parametrize("compose", [True, False])
def test_mtls_files_without_node_allow_later_deployment_configuration(offline_package, tmp_path, compose):
    if compose:
        (tmp_path / ".env").write_text(
            "TASI_VM_HOST=\nTASI_VM_CA=node ca.pem\nTASI_VM_CERT=client cert.pem\n"
            "TASI_VM_KEY=client key.pem\n", encoding="utf-8")
    args = () if compose else VM_TLS_FLAGS
    result, log = offline_package(*args, "api", compose=compose, docker_socket=False,
                                  script="startup.sh" if compose else "install.sh")
    assert result.returncode == 0, result.stderr
    assert "VM TLS files supplied" in result.stdout and "docker.sock" not in log
    assert "mode=true/false" in log and "<--network>\n<none>" in log
    assert 'if os.environ.get("TASI_VM_CA"):\n    tls_context()' in log
    assert "<TASI_VM_HOST=>" in log and "<TASI_VM_PORT=9743>" in log and "<TASI_VM_USERS=>" in log
    assert log.count("target=/run/tasi-vm/") == (3 if compose else 6)
    if compose:
        assert "<docker-compose.vm.yml>" in log
        config = yaml.safe_load((tmp_path / "docker-compose.vm.yml").read_text(encoding="utf-8"))
        api = config["services"]["api"]
        assert api["environment"]["TASI_VM_HOST"] == "${TASI_VM_HOST:-}"
        assert api["environment"]["TASI_VM_USERS"] == "${TASI_VM_USERS:-}"
        assert api["environment"]["TASI_VM_PORT"] == "${TASI_VM_PORT:-9743}"
        assert len(api["volumes"]) == 3 and all(v["read_only"] for v in api["volumes"])
    else:
        api = log.split("<-d>", 1)[1]
        assert "<TASI_VM_HOST=>" in api and "<TASI_VM_USERS=>" in api
        assert api.count(",readonly>") == 3


def test_mtls_only_preflight_failure_stops_before_replacement(offline_package):
    result, log = offline_package(*VM_TLS_FLAGS, "api", vm_image=False)
    assert result.returncode != 0 and "VM preflight failed" in result.stderr
    assert "<TASI_VM_HOST=>" in log and "<TASI_VM_CA=/run/tasi-vm/node-ca.pem>" in log
    assert "<up>" not in log and "<-d>" not in log and "<rm>" not in log


@pytest.mark.parametrize("args, overrides, expected", [
    (("--vm-sandbox", "--docker-sandbox"), {}, "mutually exclusive"),
    ((), {"TASI_REQUIRE_VM": "tru"}, "Invalid TASI_REQUIRE_VM"),
    (("--vm-users", "alice"), {}, "TASI_VM_HOST"),
    (("--vm-host", "node.test"), {}, "TASI_VM_CA"),
    (("--vm-ca", "node ca.pem"), {}, "TASI_VM_CERT"),
    (("--vm-ca", "node ca.pem", "--vm-cert", "client cert.pem"), {}, "TASI_VM_KEY"),
    ((*VM_TLS_FLAGS, "--vm-users", "*"), {}, "TASI_VM_HOST"),
    (("--docker-sandbox",), {}, "--local-dev"),
    ((), {"TASI_REQUIRE_VM": "false"}, "TASI_ALLOW_LOCAL_EXECUTION=true"),
    ((), {"TASI_ALLOW_LOCAL_EXECUTION": "true"}, "TASI_REQUIRE_VM=false"),
    (("--local-dev", "--host", "0.0.0.0"), {}, "127.0.0.1"),
    (("--local-dev",), {"VLLM_ASR_PORT": "0.0.0.0:30012"}, "127.0.0.1"),
    (("--local-dev", "--vm-host", "node.test"), {}, "mutually exclusive"),
    (("--vm-sandbox", "--local-dev"), {}, "mutually exclusive"),
    (("--local-dev",), {"TASI_VM_HOST": "node.test"}, "mutually exclusive"),
    ((*VM_FLAGS, "--vm-key", "absent.pem"), {}, "TASI_VM_KEY"),
    ((*VM_FLAGS, "--vm-port", "65536"), {}, "TASI_VM_PORT"),
    ((*VM_FLAGS, "--vm-users", "alice,*"), {}, "TASI_VM_USERS"),
])
def test_invalid_vm_settings_stop_before_startup(offline_package, args, overrides, expected):
    result, log = offline_package(*args, "api", overrides=overrides)
    assert result.returncode != 0 and expected in result.stderr
    assert not log


def test_missing_vm_support_will_not_replace_deployment(offline_package):
    result, log = offline_package(*VM_FLAGS, "api", compose=False, vm_image=False,
                                  overrides={"TASI_VM_USERS": "*"})
    assert result.returncode != 0 and "VM preflight failed" in result.stderr
    assert "<TASI_VM_USERS=*>" in log and "tls_context()" in log
    assert "<up>" not in log and "<-d>" not in log and "<rm>" not in log


@pytest.mark.parametrize("include_worker, docker_sandbox", [
    (True, False),
    (False, False),
    pytest.param(False, True, marks=pytest.mark.skipif(not sys.platform.startswith("linux"),
                                                       reason="Kata media staging requires Linux")),
])
def test_vm_guest_payload_is_separate_and_versioned(tmp_path, package_bash, include_worker, docker_sandbox):
    # Exercise the release script against a synthetic checkout. No actual
    # credentials, Docker builds, or project configuration are used.
    for relative in ("scripts/release", "scripts/vm", "config", "dist", "src/agent/vm", "src/agent/sandbox", "docker", "docs"):
        (tmp_path / relative).mkdir(parents=True)
    for name in ("build.sh", "package_docker.sh", "install.sh", "startup.sh", "shutdown.sh",
                 "uninstall.sh", "docker-compose.vm.yml", "start_execution_controller.sh", "install_kata.sh",
                 "offline_sandbox.py", "offline.yaml"):
        shutil.copyfile(ROOT / "scripts/release" / name, tmp_path / "scripts/release" / name)
    for relative in ("src/agent/sandbox/image_archive.py", "docs/offline_sandbox.md"):
        shutil.copyfile(ROOT / relative, tmp_path / relative)
    modules = {"__init__.py", "node.py", "server.py", "wire.py", "hypervisor.py", "resources.py"}
    for name in modules | {"guest.py", "skill_mount.py"}:
        shutil.copyfile(ROOT / "src/agent/vm" / name, tmp_path / "src/agent/vm" / name)
    for name in ("README.md", "prepare_guest.py", "tasi-vm-guest.service",
                 "node.example.json", "tasi-vm-node.service"):
        shutil.copyfile(ROOT / "scripts/vm" / name, tmp_path / "scripts/vm" / name)
    for relative in ("config/config.yaml", ".env.example", "docker/docker-compose.package.yml",
                     "docker/docker-compose.package.webui-tls.yml", "docker/docker-compose.sandbox.yml",
                     "src/agent/vm/client.py", "scripts/vm/local.pem", "docs/vm_packages.md",
                     "docs/vm_release.md", "docs/vm_guest.md", "docs/vm_node.md", "docs/docker_execution.md"):
        (tmp_path / relative).write_text("fixture\n", encoding="utf-8")
    (tmp_path / ".env.example").write_bytes(
        b"WEBUI_BIND_HOST=127.0.0.1\r\n"
        b"TASI_REQUIRE_VM=false\nTASI_ALLOW_LOCAL_EXECUTION=true\nSANDBOX_DOCKER_ENABLED=true\n")
    fake_build = r'''
rm() { return 0; }
python3() { "$TEST_PYTHON" "$@"; }
docker() {
  if [ "$1" = save ]; then printf '%s\n' "$@" > "${!#}"; fi
  if [ "$1" = build ]; then printf '%s\n' "$*" >> builds.log; fi
}
source ./scripts/release/build.sh --version fixture --platform arm "$@"
'''
    flags = ["--include-vm-worker"] if include_worker else []
    if docker_sandbox:
        from test.test_offline_sandbox import make_image

        flags.append("--include-docker-sandbox")
        sandbox_tar = tmp_path / "ubuntu-arm64-fixture.tar"
        make_image(sandbox_tar, "tasi-sandbox:ubuntu24.04-arm64", architecture="arm64")
        (tmp_path / "dist/tasi-sandbox-ubuntu24.04-arm64.tar.gz").write_bytes(gzip.compress(sandbox_tar.read_bytes()))
        archive = tmp_path / "dist/kata-go-static-4.4.0-arm64.tar.zst"
        archive.write_bytes(b"offline Kata fixture")
        script = tmp_path / "scripts/release/install_kata.sh"
        pin = hashlib.sha256(archive.read_bytes()).hexdigest()
        script.write_text(re.sub(r'^ARM64_SHA256 = "[0-9a-f]{64}"$', f'ARM64_SHA256 = "{pin}"',
                                 script.read_text(encoding="utf-8"), flags=re.M), encoding="utf-8")
    else:
        flags.append("--without-docker-sandbox")
    result = subprocess.run([package_bash, "-c", fake_build, "build", *flags], cwd=tmp_path,
                            env={**os.environ, "TEST_PYTHON": Path(sys.executable).as_posix()}, capture_output=True,
                            encoding="utf-8", timeout=60)
    assert result.returncode == 0, result.stderr
    package = tmp_path / "dist/tasi-agents-api-webui-external-fixture"
    defaults = (package / ".env.example").read_text().splitlines()
    package_settings = (package / "package.env").read_text().splitlines()
    assert f"DOCKER_SANDBOX_INCLUDED={str(docker_sandbox).lower()}" in package_settings
    assert "PACKAGE_WEBUI_BIND_HOST=0.0.0.0" in package_settings
    packaged_images = (package / "images/tasi-agents-images.list").read_text().splitlines()
    assert packaged_images[:2] == ["tasi-agents/api:fixture", "tasi-agents/webui:fixture"]
    assert ("tasi-agents/execution-worker:fixture" in packaged_images) == docker_sandbox
    assert not any(line.startswith("WEBUI_BIND_HOST=") for line in defaults)
    assert "TASI_ALLOW_LOCAL_EXECUTION=false" in defaults and "SANDBOX_DOCKER_ENABLED=false" in defaults
    guest, node = package / "guest-media", package / "vm-node"
    assert "tasi-agent-runtime" not in (package / "images/tasi-agents-images.tar").read_text()
    commands = (tmp_path / "builds.log").read_text().splitlines()
    execution = [cmd for cmd in commands if "Dockerfile.execution-" in cmd]
    images = (package / "images/tasi-agents-images.tar").read_text().splitlines()
    assert (package / "start_execution_controller.sh").is_file() == docker_sandbox
    installer = package / "install_kata.sh"
    assert installer.is_file() == docker_sandbox
    assert ("sudo bash ./install.sh" in result.stdout) == docker_sandbox
    assert (package / "docs/docker_execution.md").is_file() == docker_sandbox
    assert not (package / ".execution-deployment-id").exists()
    if docker_sandbox:
        assert installer.read_bytes() == script.read_bytes()
        assert (package / archive.name).read_bytes() == archive.read_bytes()
        assert os.access(installer, os.X_OK)
        assert {"TASI_REQUIRE_VM=false", "TASI_EXECUTION_BACKEND=docker", "TASI_DOCKER_USERS=*"}.issubset(defaults)
        deps, worker, controller = execution
        assert all("--platform linux/arm64" in cmd for cmd in execution)
        assert all("--network none --pull=false" in cmd for cmd in (worker, controller))
        assert "--build-arg API_IMAGE=tasi-agents/api:fixture" in deps and deps.endswith("/docker")
        assert "--build-arg DEPS_IMAGE=tasi-agents/execution-deps:fixture" in worker
        assert "Dockerfile.execution-controller" in controller
        assert deps.rsplit(" ", 1)[-1] == worker.rsplit(" ", 1)[-1] + "/docker"
        assert worker.rsplit(" ", 1)[-1] == controller.rsplit(" ", 1)[-1]
        assert {"tasi-agents/execution-worker:fixture", "tasi-agents/execution-controller:fixture"}.issubset(images)
        assert "tasi-agents/execution-deps:fixture" not in images
    else:
        assert defaults == ["TASI_REQUIRE_VM=true", "TASI_ALLOW_LOCAL_EXECUTION=false", "SANDBOX_DOCKER_ENABLED=false"]
        assert not execution and not any("execution-" in name for name in images)
    assert (package / "docker-compose.vm.yml").is_file()
    for name in ("vm_release.md", "vm_guest.md", "vm_node.md", "vm_packages.md"):
        assert (package / "docs" / name).is_file()
    assert (package / "scripts/vm/README.md").is_file()
    if not include_worker:
        assert not guest.exists() and not node.exists()
        assert not any("Dockerfile.vm-worker" in cmd for cmd in commands)
        return
    assert any("--platform linux/amd64" in cmd and "Dockerfile.vm-worker" in cmd for cmd in commands)
    expected_guest = {"guest.py", "skill_mount.py", "prepare_guest.py", "tasi-vm-guest.service", "runtime.tar"}
    expected_node = {f"src/agent/vm/{name}" for name in modules} | {
        "scripts/vm/node.example.json", "scripts/vm/tasi-vm-node.service"}
    for folder, expected in ((guest, expected_guest), (node, expected_node)):
        actual = {f.relative_to(folder).as_posix() for f in folder.rglob("*") if f.is_file()}
        assert actual == expected | {"SHA256SUMS"}
        hashes = {name.lstrip("*"): digest for digest, name in
                  (line.split() for line in (folder / "SHA256SUMS").read_text().splitlines())}
        assert hashes == {name: hashlib.sha256((folder / name).read_bytes()).hexdigest() for name in expected}
    archive = guest / "runtime.tar"
    assert "tasi-agent-runtime:fixture" in archive.read_text()
    subprocess.run([sys.executable, "-I", "prepare_guest.py", "verify", "--archive", "runtime.tar",
                    "--sha256", hashlib.sha256(archive.read_bytes()).hexdigest()], cwd=guest, check=True)
    subprocess.run([sys.executable, "-I", "-B", "-c",
                    "import sys;sys.path.insert(0,'src/agent');import vm.server,vm.node,vm.hypervisor"],
                   cwd=node, check=True)
