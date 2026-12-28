"""Offline packager tests use only synthetic tar files and local directories."""
import gzip
import hashlib
import io
import json
from pathlib import Path
import re
import runpy
import shutil
import subprocess
import sys
import tarfile
from unittest.mock import Mock

import pytest


ROOT = Path(__file__).resolve().parents[1]
kit = runpy.run_path(str(ROOT / "scripts/release/offline_sandbox.py"))


def make_image(path, tag, *, architecture="amd64"):
    config = {"os": "linux", "architecture": architecture, "rootfs": {"diff_ids": ["sha256:" + "0" * 64]}}
    manifest = [{"Config": "config.json", "RepoTags": [tag], "Layers": ["layer.tar"]}]
    with tarfile.open(path, "w") as image:
        for name, data in (("manifest.json", manifest), ("config.json", config), ("layer.tar", {})):
            raw = json.dumps(data).encode()
            info = tarfile.TarInfo(name)
            info.size = len(raw)
            image.addfile(info, io.BytesIO(raw))
    return hashlib.sha256(path.read_bytes()).hexdigest()


def managed(store, image, key):
    folder = store / key
    folder.mkdir(parents=True)
    (folder / "archive").write_bytes(image.read_bytes())
    (folder / "metadata.json").write_text(json.dumps({
        "id": key, "size": image.stat().st_size, "filename": "saved.tar", "source": "snapshot",
    }))


def test_offline_stage_deduplicates_and_excludes_unmanaged_files(tmp_path):
    media = tmp_path / "media"
    first, second = tmp_path / "ubuntu.tar", tmp_path / "custom.tar"
    k1 = make_image(first, "ubuntu:24.04")
    k2 = make_image(second, "custom:1")
    store = tmp_path / "vm-images"
    managed(store, second, k2)
    (store / "unmanaged.tar").write_bytes(b"must not be copied")
    kit["stage"](media, [first, first], store, k2)
    assert {f.name for f in media.iterdir()} == {k1, k2, "manifest.json"}
    assert json.loads((media / "manifest.json").read_text()) == {
        "version": 1, "default": k2, "images": [
            {"filename": "ubuntu.tar", "id": k1, "source": "upload"},
            {"filename": "saved.tar", "id": k2, "source": "snapshot"},
        ],
    }


def test_invalid_or_missing_offline_images_stop_the_build(tmp_path):
    image = tmp_path / "ubuntu.tar"
    image.write_bytes(b"not docker save")
    with pytest.raises(ValueError):
        kit["stage"](tmp_path / "bad", [image], None, None)
    with pytest.raises(ValueError, match="at least one"):
        kit["stage"](tmp_path / "empty", [], None, None)
    make_image(image, "ubuntu:latest")
    with pytest.raises(ValueError, match="--default-sandbox-image"):
        kit["stage"](tmp_path / "unknown", [image], None, "a" * 64)
    managed(tmp_path / "store", image, "f" * 64)
    with pytest.raises(ValueError, match="checksum"):
        kit["stage"](tmp_path / "corrupt", [], tmp_path / "store", None)


def test_symlink_cannot_supply_a_managed_archive(tmp_path):
    image = tmp_path / "image.tar"
    key = make_image(image, "ubuntu:24.04")
    directory = tmp_path / "store"
    managed(directory, image, key)
    archive = directory / key / "archive"
    archive.unlink()
    try:
        archive.symlink_to(image)
    except OSError:
        pytest.skip("symlinks disabled")
    with pytest.raises(ValueError, match="regular file"):
        kit["stage"](tmp_path / "out", [], directory, None)


def test_sandbox_archive_selection_respects_target_architecture(tmp_path):
    dist = tmp_path / "images"
    dist.mkdir()
    amd64 = dist / "tasi-sandbox-amd64.tar"
    make_image(amd64, "test:amd64")
    with pytest.raises(ValueError, match="must match linux/arm64"):
        kit["stage"](tmp_path / "bad", [amd64], None, None, architecture="arm64")
    builtin = tmp_path / "builtin"
    kit["stage"](builtin, [], None, None, discover=dist, architecture="arm64")
    assert json.loads((builtin / "manifest.json").read_text()) == kit["BUILTIN_MANIFEST"]
    key = make_image(dist / "tasi-sandbox-arm64.tar", "test:arm64", architecture="arm64")
    selected = tmp_path / "selected"
    kit["stage"](selected, [], None, None, discover=dist, architecture="arm64")
    assert {p.name for p in selected.iterdir()} == {"manifest.json", key}
    assert json.loads((selected / "manifest.json").read_text())["default"] == key


@pytest.mark.parametrize("mode", ["docker", "kata"])
def test_offline_install_registers_and_prepares_arm64_default_image(tmp_path, monkeypatch, mode):
    from src.agent.sandbox import sandbox_service
    from src.agent.sandbox.vm_image_store import VmImageStore
    from src.agent.vm import settings, wire

    archive = tmp_path / "ubuntu24.04-arm64.tar"
    key = make_image(archive, "ubuntu:24.04", architecture="arm64")
    media = tmp_path / "media"
    kit["stage"](media, [archive], None, None, architecture="arm64")
    store = VmImageStore(tmp_path)
    prepare = Mock()
    update = Mock()
    admin = Mock()
    with monkeypatch.context() as patch:
        patch.setitem(kit["seed"].__globals__, "provision_admin", admin)
        patch.setattr(sandbox_service, "vm_image_store", lambda: store)
        patch.setattr(wire, "admin", lambda _: {"isolation_ready": True, "sandbox_mode": mode})
        patch.setattr(wire, "prepare_stored_image", prepare)
        patch.setattr(settings, "execution", lambda: settings.ExecutionSettings(
            runtime="docker", resources=None, revision="0" * 32))
        patch.setattr(settings, "update_execution", update)
        kit["seed"](media)
    assert [item["id"] for item in store.images()] == [key]
    prepare.assert_called_once_with(key)
    assert update.call_args.args[0].archive_id == key
    admin.assert_called_once_with()


@pytest.mark.parametrize("configured_password, interrupted", [
    ("fixture-password#=$literal", False),
    (None, False),
    (None, True),
])
def test_offline_admin_respects_env_or_records_random_password(
        tmp_path, monkeypatch, capsys, configured_password, interrupted):
    from src.api.sys_api import user_api
    from src.common.data_base import SQLiteClient

    database = SQLiteClient(str(tmp_path / "workspace" / "database.db"))
    password_file = tmp_path / "admin-password"
    monkeypatch.setattr(user_api, "_get_user_db_client", lambda: database)
    monkeypatch.setattr(user_api, "get_user_store_path", lambda: tmp_path / "users.json")
    monkeypatch.setattr(user_api, "sync_user_resources", Mock())
    monkeypatch.setitem(kit["provision_admin"].__globals__, "ADMIN_PASSWORD_FILE", password_file)
    monkeypatch.setenv("DEFAULT_ADMIN_USERNAME", "operator")
    monkeypatch.setenv("DEFAULT_ADMIN_PASSWORD", configured_password or "")
    monkeypatch.delenv("DEFAULT_ADMIN_PHONE", raising=False)

    if interrupted:
        with monkeypatch.context() as patch:
            patch.setattr(user_api, "ensure_default_admin_from_env",
                          Mock(side_effect=RuntimeError("Simulated provisioning failure")))
            with pytest.raises(RuntimeError, match="Simulated provisioning failure"):
                kit["provision_admin"]()
        saved = password_file.read_bytes()
        assert not user_api._read_user_store()["users"]

    kit["provision_admin"]()
    if interrupted:
        assert password_file.read_bytes() == saved
    password = configured_password or password_file.read_text().rstrip("\n")
    assert password and password not in capsys.readouterr().out
    assert password_file.exists() == (configured_password is None)
    if password_file.exists() and sys.platform != "win32":
        assert password_file.stat().st_mode & 0o077 == 0
    original = user_api._read_user_store()["users"]
    assert user_api._verify_password(password, original["operator"]["password_hash"])
    monkeypatch.setenv("DEFAULT_ADMIN_USERNAME", "second")
    monkeypatch.setenv("DEFAULT_ADMIN_PASSWORD", "changed-fixture-password")
    kit["provision_admin"]()
    assert user_api._read_user_store()["users"] == original


@pytest.mark.skipif(sys.platform != "linux", reason="Linux credential file permissions")
def test_offline_admin_rejects_linked_or_public_bootstrap_file(tmp_path, monkeypatch):
    from src.api.sys_api import user_api

    password_file = tmp_path / "admin-password"
    unsafe = tmp_path / "unsafe"
    unsafe.write_bytes(b"A" * 32 + b"\n")
    unsafe.chmod(0o644)
    monkeypatch.setitem(kit["provision_admin"].__globals__, "ADMIN_PASSWORD_FILE", password_file)
    monkeypatch.delenv("DEFAULT_ADMIN_PASSWORD", raising=False)
    monkeypatch.setattr(user_api, "_read_user_store", lambda: {"users": {}})
    provision = Mock()
    monkeypatch.setattr(user_api, "ensure_default_admin_from_env", provision)

    password_file.symlink_to(unsafe)
    with pytest.raises(RuntimeError, match="linked bootstrap password"):
        kit["provision_admin"]()
    password_file.unlink()
    unsafe.rename(password_file)
    with pytest.raises(RuntimeError, match="private bootstrap password"):
        kit["provision_admin"]()
    provision.assert_not_called()


@pytest.mark.skipif(not sys.platform.startswith("linux"), reason="needs GNU tar, bash and python3")
@pytest.mark.parametrize("args,custom", [
    ([], True),
    (["--platform", "amd64"], False),
    (["--platform", "amd64", "--from-images", "cached"], False),
    (["--platform", "arm", "--variant", "api-webui-external"], True),
    (["--platform", "linux/arm64"], False),
    (["--platform", "arm64", "--sandbox-image", "explicit.tar"], False),
    (["--platform", "amd64", "--offline-sandbox", "--kata-archive", "release.tar.zst"], True),
    (["--platform", "amd64", "--variant", "api-webui-mineru"], True),
    (["--platform", "amd64", "--variant", "api-webui-mineru-embedding-rerank"], True),
    (["--platform", "amd64", "--variant", "api-webui-mineru-embedding-rerank-asr-tts"], True),
])
def test_build_full_offline_kit_from_clean_source(tmp_path, args, custom):
    # Copy only the release scripts. Neither a daemon nor real installation
    # secrets are used by this test.
    release = tmp_path / "scripts/release"
    shutil.copytree(ROOT / "scripts/release", release)
    for name in ("src/agent/sandbox/image_archive.py", "src/common/startup_settings.py", "scripts/vm/README.md",
                 "docker/Dockerfile.execution-controller",
                 "docker/ubuntu24.04/Dockerfile",
                 "docker/docker-compose.onlyoffice.yml",
                 "docker/docker-compose.package.yml", "docker/docker-compose.package.webui-tls.yml",
                 "docker/docker-compose.sandbox.yml", "docs/offline_sandbox.md", "docs/docker_execution.md",
                 "docs/vm_release.md", "docs/vm_guest.md", "docs/vm_node.md", "docs/vm_packages.md"):
        (tmp_path / name).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / name, tmp_path / name)
    if "--from-images" in args:
        shutil.copytree(ROOT / "src/agent/vm", tmp_path / "src/agent/vm")
    (tmp_path / "config").mkdir()
    (tmp_path / "config/config.yaml").write_text("never-include-this")
    (tmp_path / ".env.example").write_text("never-include-this")
    (tmp_path / "dist").mkdir()
    for component in ("mineru", "vllm-kb", "vllm-audio"):
        (tmp_path / f".env.{component}.example").write_text("")
    for suffix in ("mineru", "mineru-ascend", "vllm-kb", "vllm-ascend-kb", "vllm-audio", "vllm-ascend-audio"):
        (tmp_path / f"docker/docker-compose.package.{suffix}.yml").touch()
    architecture = "arm64" if {"arm", "arm64", "linux/arm64"} & set(args) else "amd64"
    if architecture == "arm64":
        make_image(tmp_path / "dist/tasi-sandbox-x86.tar", "ubuntu:amd64")
    if custom:
        extra_key = make_image(tmp_path / "dist/tasi-sandbox-example.tar", "extra:1", architecture=architecture)
    ubuntu_archive_name = f"tasi-sandbox-ubuntu24.04-{architecture}.tar.gz"
    ubuntu_cache = tmp_path / ".tmp/release-cache/sandbox" / ubuntu_archive_name
    legacy_ubuntu_archive = tmp_path / "dist" / ubuntu_archive_name
    ubuntu_fixture = tmp_path / "ubuntu-tool-fixture.tar"
    make_image(ubuntu_fixture, f"tasi-sandbox:ubuntu24.04-{architecture}", architecture=architecture)
    if "--from-images" in args:
        legacy_ubuntu_archive.write_bytes(gzip.compress(ubuntu_fixture.read_bytes()))
    if "--sandbox-image" in args:
        explicit_key = make_image(tmp_path / "explicit.tar", "explicit:1", architecture=architecture)
    archive_name = f"kata-go-static-4.4.0-{architecture}.tar.zst"
    kata = tmp_path / ("release.tar.zst" if "--kata-archive" in args else f"dist/{archive_name}")
    kata.write_bytes(b"sha256 fixture")
    installer = release / "install_kata.sh"
    pin = hashlib.sha256(kata.read_bytes()).hexdigest()
    pin_name = "ARM64_SHA256" if architecture == "arm64" else "SHA256"
    installer.write_text(re.sub(rf'^{pin_name} = "[0-9a-f]{{64}}"$', f'{pin_name} = "{pin}"',
                                installer.read_text(), flags=re.M))
    docker = r'''
docker() {
    case "$1" in
        build)
            echo "$@" >> commands
            if [[ "${!#}" == - ]]; then tar -tf - > controller-context; fi
            ;;
        image)
            if [[ "$2" == save && "$3" == tasi-sandbox:ubuntu24.04-* ]]; then
                cat ubuntu-tool-fixture.tar
                return
            fi
            [[ "$2" == inspect && "${!#}" == *:cached ]] || return 1
            case "$4" in
                '{{.Os}}/{{.Architecture}}') echo linux/amd64 ;;
                *io.tasi.ssh-proxy*) echo 1 ;;
                *) return 1 ;;
            esac
            ;;
        tag) echo "$@" >> tags ;;
        save) printf '%s\n' "$@" > "${!#}" ;;
        *) exit 90 ;;
    esac
}
uname() { echo x86_64; }
source scripts/release/build.sh --version kit "$@"
'''
    command = ["bash", "-c", docker, "build", *args]
    subprocess.run(command, check=True, cwd=tmp_path, timeout=30, capture_output=True)
    commands = (tmp_path / "commands").read_text().splitlines()
    assert all(f"--platform linux/{architecture}" in cmd for cmd in commands)
    if "--from-images" in args:
        assert (tmp_path / "tags").read_text().splitlines() == [
            "tag tasi-agents/execution-worker:cached tasi-agents/execution-worker:kit"
        ]
        controller = next(cmd for cmd in commands if "Dockerfile.execution-controller" in cmd)
        assert "--network none --pull=false" in controller
        assert "--build-arg CONTROLLER_BASE_IMAGE=tasi-agents/execution-controller:cached" in controller
        context = (tmp_path / "controller-context").read_text().splitlines()
        assert "src/agent/vm/docker_backend.py" in context
        assert "src/agent/vm/moby-24.0.9-seccomp.json" in context
        assert "src/agent/vm/moby-24.0.9-seccomp.LICENSE" in context
        assert all(path.startswith(("src/agent/vm/", "src/agent/sandbox/image_archive.py",
                                    "docker/Dockerfile.execution-controller")) and "__pycache__" not in path
                   for path in context)
    variant = args[args.index("--variant") + 1] if "--variant" in args else "api-webui-external"
    name = f"tasi-agents-{variant}-kit"
    package = tmp_path / "dist" / name
    assert "never-include-this" not in (package / ".env.example").read_text()
    assert (package / "config/config.yaml").read_bytes() == (release / "offline.yaml").read_bytes()
    manifest = json.loads((package / "images/sandbox/manifest.json").read_text())
    kit["validate"](manifest)
    ubuntu_builds = [cmd for cmd in commands if "/docker/ubuntu24.04/Dockerfile" in cmd]
    assert not legacy_ubuntu_archive.exists()
    if "--sandbox-image" in args:
        assert not ubuntu_builds and not ubuntu_cache.exists()
        assert manifest["default"] == explicit_key
        assert [item["filename"] for item in manifest["images"]] == ["explicit.tar"]
    else:
        assert len(ubuntu_builds) == (0 if "--from-images" in args else 1)
        assert gzip.decompress(ubuntu_cache.read_bytes()) == ubuntu_fixture.read_bytes()
        ubuntu_key = hashlib.sha256(ubuntu_cache.read_bytes()).hexdigest()
        assert manifest["default"] == ubuntu_key
        assert manifest["images"][0]["filename"] == ubuntu_archive_name
        assert (package / "images/sandbox" / ubuntu_key).is_file()
        if custom:
            assert (package / "images/sandbox" / extra_key).is_file()
    assert (package / archive_name).read_bytes() == kata.read_bytes()
    assert "OFFLINE_SANDBOX_INCLUDED=true" in (package / "package.env").read_text()
    for service in ("api", "webui", "execution-worker", "execution-controller"):
        assert f"tasi-agents/{service}:kit" in (package / "images/tasi-agents-images.tar").read_text()
    subprocess.run(["sha256sum", "--strict", "-c", "SHA256SUMS"], cwd=package, check=True)
    subprocess.run(["sha256sum", "-c", f"{name}.tar.gz.sha256"], cwd=package.parent, check=True)
    with tarfile.open(package.parent / f"{name}.tar.gz") as archive:
        files = set(archive.getnames())
        assert archive.extractfile(f"{name}/{archive_name}").read() == kata.read_bytes()
        assert archive.getmember(f"{name}/images/sandbox/{manifest['default']}").isfile()
        if "--sandbox-image" not in args:
            assert archive.extractfile(f"{name}/images/sandbox/{manifest['default']}").read() == ubuntu_cache.read_bytes()
        assert archive.getmember(f"{name}/install_kata.sh").mode & 0o111
    assert {f"{name}/{script}" for script in ("install.sh", "README.md", "offline_sandbox.py", "startup_settings.py",
            "install_kata.sh", "start_execution_controller.sh")} <= files
    assert not ({f"{name}/workspace", f"{name}/.env", f"{name}/.bootstrap"} & files)
    if not args:
        (tmp_path / "commands").write_text("")
        subprocess.run([*command, "--output-dir", "cached-build"], check=True, cwd=tmp_path,
                       timeout=30, capture_output=True)
        cached_commands = (tmp_path / "commands").read_text()
        assert "/docker/ubuntu24.04/Dockerfile" not in cached_commands
        kata.write_bytes(b"corrupt cache")
        result = subprocess.run([*command, "--output-dir", "broken"], cwd=tmp_path, capture_output=True, timeout=10)
        assert result.returncode and b"SHA-256" in result.stderr
        assert not (tmp_path / "broken" / f"{name}.tar.gz").exists()
    if "--from-images" in args:
        ubuntu_cache.unlink()
        result = subprocess.run([*command, "--output-dir", "missing-media"], cwd=tmp_path,
                                capture_output=True, timeout=15)
        assert result.returncode and b"Missing cached Ubuntu sandbox" in result.stderr
        assert not (tmp_path / "missing-media" / f"{name}.tar.gz").exists()


@pytest.mark.skipif(not sys.platform.startswith("linux"), reason="needs bash")
@pytest.mark.parametrize("args", [
    ["--without-docker-sandbox", "--offline-sandbox"],
    ["--without-docker-sandbox", "--kata-archive", "local.tar.zst"],
    ["--platform", "linux/riscv64"],
])
def test_build_does_not_silently_omit_kata(tmp_path, args):
    result = subprocess.run(["bash", str(ROOT / "scripts/release/build.sh"), "--output-dir",
                             str(tmp_path), *args], capture_output=True, timeout=10)
    assert result.returncode and b"--without-docker-sandbox" in result.stderr
    assert not list(tmp_path.iterdir())
