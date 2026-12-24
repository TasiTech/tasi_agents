"""Deployment-local inventory with explicit provenance and private Docker tags."""
from __future__ import annotations

import json
import os
import re
import sqlite3
import tempfile
from contextlib import closing, contextmanager
from pathlib import Path

from . import docker_backend
from .environment_image import save_environment
from .image_archive import prepare_upload


def snapshot_name(reference: str) -> str:
    reference = reference.strip()
    if len(reference) > 128 or not re.fullmatch(
        r"[a-z0-9]+(?:[._/-][a-z0-9]+)*(?::[A-Za-z0-9_][A-Za-z0-9_.-]{0,127})?", reference
    ):
        raise ValueError("Use a lowercase image name and an optional tag, for example reports:v1")
    return reference if ":" in reference else reference + ":latest"


class ImageStore:
    def __init__(self, directory: Path):
        self.path = directory / "images.sqlite3"
        if self.path.is_symlink():
            raise ValueError("Sandbox image inventory cannot be a link")
        self.namespace = "tasi-sandbox-" + docker_backend.deployment_id()
        # The legacy registry mixed host registrations and uploads. It cannot
        # establish that a user supplied an image and grants no export rights.
        with self.connect() as db:
            db.execute("""CREATE TABLE IF NOT EXISTS images (
                id TEXT PRIMARY KEY, tags TEXT NOT NULL, size INTEGER NOT NULL,
                created_at TEXT NOT NULL, source TEXT NOT NULL, private_tag TEXT UNIQUE NOT NULL)""")

    @contextmanager
    def connect(self, *, write=False):
        with closing(sqlite3.connect(self.path, timeout=15)) as db, db:
            db.row_factory = sqlite3.Row
            if write:
                db.execute("BEGIN IMMEDIATE")
            yield db

    @staticmethod
    def _public(row):
        return {"id": row["id"], "tags": json.loads(row["tags"]), "size": row["size"],
                "created_at": row["created_at"], "source": row["source"], "managed": True}

    def images(self):
        with self.connect() as db:
            return [self._public(row) for row in db.execute("SELECT * FROM images ORDER BY rowid DESC")]

    @classmethod
    def managed_history(cls, directory: Path):
        """Read only previously managed entries without opening a Docker connection."""
        path = directory / "images.sqlite3"
        if not path.is_file() or path.is_symlink() or path.is_junction():
            return []
        with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as db:
            db.row_factory = sqlite3.Row
            rows = db.execute("SELECT * FROM images WHERE source IN ('upload', 'snapshot') ORDER BY rowid DESC")
            return [cls._public(row) for row in rows]

    @staticmethod
    def _require(db, image_id):
        row = db.execute("SELECT * FROM images WHERE id=?", (image_id,)).fetchone()
        if row is None:
            raise ValueError("Choose a sandbox image uploaded or saved in this deployment")
        return row

    def require(self, image_id):
        with self.connect() as db:
            self._require(db, image_id)

    @staticmethod
    def _check_tag(api, row):
        from docker.errors import ImageNotFound

        try:
            image = api.images.get(row["private_tag"])
        except ImageNotFound:
            return None
        if image.id != row["id"]:
            raise ValueError("The sandbox image tag has changed. Upload the original image again.")
        return image

    @staticmethod
    def _record(db, image, tags, source, private_tag):
        db.execute("""INSERT INTO images VALUES(?,?,?,?,?,?)
                      ON CONFLICT(id) DO UPDATE SET tags=excluded.tags,private_tag=excluded.private_tag""",
                   (image.id, json.dumps(tags), image.attrs.get("Size", 0), image.attrs.get("Created", ""),
                    source, private_tag))
        return ImageStore._public(ImageStore._require(db, image.id))

    def upload(self, stream):
        with prepare_upload(stream, self.namespace) as (packed, entries), closing(docker_backend.policy_client()) as api:
            api.api.timeout = 600
            new_tags = []
            try:
                with self.connect(write=True) as db:
                    for entry in entries:
                        if self._check_tag(api, entry) is None:
                            new_tags.append(entry)
                    api.images.load(packed)
                    images = []
                    for entry in entries:
                        image = self._check_tag(api, entry)
                        if image is None:
                            raise ValueError("Docker could not import the supplied image")
                        previous = db.execute("SELECT tags FROM images WHERE id=?", (image.id,)).fetchone()
                        tags = json.loads(previous["tags"]) if previous else []
                        tags.extend(tag for tag in entry["tags"] if tag not in tags)
                        images.append(self._record(db, image, tags, "upload", entry["private_tag"]))
                    return images
            except Exception:
                for entry in new_tags:
                    if self._check_tag(api, entry) is not None:
                        api.images.remove(entry["private_tag"], force=False, noprune=True)
                raise

    def snapshot(self, api, container, reference: str, default_image: str):
        name = snapshot_name(reference)
        image_id = container.attrs["Image"]
        if container.labels.get("tasi.sandbox.image_id") != image_id:
            raise ValueError("The sandbox base image has changed")
        api.api.timeout = 600
        with self.connect(write=True) as db:
            if not db.execute("SELECT 1 FROM images WHERE id=?", (image_id,)).fetchone():
                # A deployment can seed the first sandbox with its built-in image.
                if default_image != "tasi-sandbox:latest" or api.images.get(default_image).id != image_id:
                    raise ValueError("Upload the sandbox base image before saving its environment")
            if any(name in json.loads(row["tags"]) for row in db.execute("SELECT tags FROM images")):
                raise ValueError("This sandbox image name is in use. Choose a different name or version.")
            image = save_environment(api, container)
            digest = image.id.removeprefix("sha256:")
            tag = f"{self.namespace}:{digest}"
            try:
                if not image.tag(self.namespace, tag=digest):
                    raise ValueError("Docker could not tag the saved environment")
                return self._record(db, image, [name], "snapshot", tag)
            except Exception:
                api.images.remove(image.id, force=False, noprune=True)
                raise

    @contextmanager
    def export(self, image_id):
        with self.connect() as db:
            row = self._require(db, image_id)
        tags = json.loads(row["tags"])
        with tempfile.TemporaryFile() as raw:
            with closing(docker_backend.policy_client()) as api:
                api.api.timeout = 600
                image = self._check_tag(api, row)
                if image is None:
                    raise ValueError("Sandbox image is missing. Upload it again before exporting.")
                limit = int(os.getenv("TASI_SANDBOX_MAX_IMAGE_BYTES", str(8 * 1024 ** 3)))
                for chunk in image.save(named=False):
                    if raw.tell() + len(chunk) > limit:
                        raise ValueError("The image exceeds the archive size limit")
                    raw.write(chunk)
            with prepare_upload(raw, self.namespace, export_tags={image_id: tags}) as (packed, _):
                filename = re.sub(r"[^A-Za-z0-9_.-]+", "-", tags[0] if tags else image_id)[:150]
                yield filename + ".tar", packed

    def delete(self, image_id, selected):
        with self.connect(write=True) as db:
            row = self._require(db, image_id)
            if selected == image_id:
                raise ValueError("Cannot delete the configured sandbox image")
            with closing(docker_backend.policy_client()) as api:
                if self._check_tag(api, row) is not None:
                    instances = api.containers.list(all=True, filters=docker_backend.container_filter())
                    if any(item.attrs.get("Image") == image_id for item in instances):
                        raise ValueError("Remove instances using this sandbox image before deleting it")
                    api.images.remove(row["private_tag"], force=False, noprune=True)
            db.execute("DELETE FROM images WHERE id=?", (image_id,))
