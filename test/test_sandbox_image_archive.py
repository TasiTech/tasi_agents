import gzip
import hashlib
import io
import json
import tarfile

import pytest

from src.agent.sandbox.image_archive import prepare_upload


NAMESPACE = "tasi-sandbox-test/upload"
LAYER = b"example layer"
LAYER_DIGEST = hashlib.sha256(LAYER).hexdigest()
CONFIG = json.dumps({"os": "linux", "rootfs": {"type": "layers", "diff_ids": ["sha256:" + LAYER_DIGEST]}}).encode()
CONFIG_DIGEST = hashlib.sha256(CONFIG).hexdigest()
IMAGE_ID = "sha256:" + CONFIG_DIGEST


def archive(files):
    stream = io.BytesIO()
    with tarfile.open(fileobj=stream, mode="w") as tar:
        for path, value in files:
            info = tarfile.TarInfo(path)
            if value is None:
                info.type = tarfile.SYMTYPE
                info.linkname = "manifest.json"
                tar.addfile(info)
            else:
                info.size = len(value)
                tar.addfile(info, io.BytesIO(value))
    stream.seek(0)
    return stream


def docker_save(*, modern=False, tags=None, extra=()):
    config = f"blobs/sha256/{CONFIG_DIGEST}" if modern else CONFIG_DIGEST + ".json"
    layer = f"blobs/sha256/{LAYER_DIGEST}" if modern else "legacy/layer.tar"
    item = {"Config": config, "RepoTags": tags, "Layers": [layer]}
    return archive([
        (layer, LAYER), (config, CONFIG), ("manifest.json", json.dumps([item]).encode()),
        ("repositories", b"old names"), ("index.json", b"other images"), *extra,
    ])


@pytest.mark.parametrize("modern", [False, True])
@pytest.mark.parametrize("compressed", [False, True])
def test_upload_retags_and_strips_extra_metadata(modern, compressed):
    tags = ["example.test:5000/demo/python:v1", "other:latest"]
    source = docker_save(modern=modern, tags=tags)
    if compressed:
        source = io.BytesIO(gzip.compress(source.getvalue()))
    with prepare_upload(source, NAMESPACE) as (packed, entries):
        tag = NAMESPACE + ":" + CONFIG_DIGEST
        assert entries == [{"id": IMAGE_ID, "tags": tags, "private_tag": tag}]
        with tarfile.open(fileobj=packed) as tar:
            item, = json.load(tar.extractfile("manifest.json"))
            assert item["RepoTags"] == [tag]
            assert set(tar.getnames()) == {"manifest.json", item["Config"], *item["Layers"]}
            assert tar.extractfile(item["Config"]).read() == CONFIG
            assert tar.extractfile(item["Layers"][0]).read() == LAYER
    assert packed.closed


def test_multiple_images_share_layers_and_merge_aliases():
    other = json.dumps({**json.loads(CONFIG), "architecture": "amd64"}).encode()
    manifest = [
        {"Layers": ["layer.tar"], "Config": "first.json", "RepoTags": ["one:v1"]},
        {"Layers": ["layer.tar"], "Config": "first.json", "RepoTags": ["one:v1", "one:latest"]},
        {"Layers": ["layer.tar"], "Config": "second.json", "RepoTags": None},
    ]
    source = archive([
        ("manifest.json", json.dumps(manifest).encode()), ("first.json", CONFIG),
        ("second.json", other), ("layer.tar", LAYER),
    ])
    with prepare_upload(source, NAMESPACE) as (packed, entries):
        assert [entry["tags"] for entry in entries] == [["one:v1", "one:latest"], []]
        with tarfile.open(fileobj=packed) as tar:
            first, second = json.load(tar.extractfile("manifest.json"))
            assert first["Layers"] == second["Layers"]
            assert len(tar.getnames()) == 4


def test_export_uses_verified_display_name_and_can_be_reimported():
    with prepare_upload(docker_save(), NAMESPACE, export_tags={IMAGE_ID: ["reports:v1"]}) as (packed, _):
        with prepare_upload(packed, "another-namespace") as (_, entries):
            assert entries == [{"id": IMAGE_ID, "tags": ["reports:v1"], "private_tag": "another-namespace:" + CONFIG_DIGEST}]
    with pytest.raises(ValueError, match="unexpected"):
        with prepare_upload(docker_save(), NAMESPACE, export_tags={"other-id": ["reports:v1"]}):
            pytest.fail("Exported the wrong image")


@pytest.mark.parametrize("source", [
    io.BytesIO(b"invalid"),
    io.BytesIO(b"\x1f\x8b"),
    archive([("manifest.json", b"[")]),
    archive([("manifest.json", b"[]")]),
    archive([("manifest.json", b'[{"Config":"missing.json","Layers":[]}]')]),
    docker_save(extra=[("manifest.json", b"[]")]),
    docker_save(extra=[("./manifest.json", b"[]")]),
    docker_save(extra=[("link", None)]),
    docker_save(extra=[("sub/../notes", b"")]),
    docker_save(extra=[("/path", b"")]),
    docker_save(tags="a string"),
])
def test_reject_malformed_or_ambiguous_archive(source):
    with pytest.raises(ValueError):
        with prepare_upload(source, NAMESPACE):
            pytest.fail("Invalid image archive accepted")


def test_bound_expanded_size(monkeypatch):
    monkeypatch.setenv("TASI_SANDBOX_MAX_IMAGE_BYTES", "1024")
    source = io.BytesIO(gzip.compress(docker_save().getvalue()))
    with pytest.raises(ValueError, match="Expanded"):
        with prepare_upload(source, NAMESPACE):
            pytest.fail("Expanded size limit was ignored")


def test_refuse_oversized_extended_tar_header():
    header = tarfile.TarInfo("PaxHeader")
    header.type = tarfile.XHDTYPE
    header.size = 128 * 1024
    with pytest.raises(ValueError, match="header size"):
        with prepare_upload(io.BytesIO(header.tobuf()), NAMESPACE):
            pytest.fail("Invalid extended header accepted")
