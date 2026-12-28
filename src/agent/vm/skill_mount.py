"""Standalone guest supervisor helper. Never import user code or follow workspace links."""
import base64
from contextlib import contextmanager
import os
from pathlib import Path
import re
import shutil
import tempfile


@contextmanager
def stage_skills(work: Path, skills, *, in_workspace=False, owner=0):
    """Stage selected skills for a read-only mount or publish a protected workspace directory."""
    target = work / ".skills"
    if not skills and (in_workspace or not os.path.lexists(target)):
        yield None
        return
    if in_workspace and os.path.lexists(target):
        raise ValueError("Reserved skill path already exists")
    if target.is_symlink() or (target.exists() and not target.is_dir()):
        raise ValueError("Invalid skill mount point")
    # The session is reserved and no worker is running yet. Do not overwrite
    # or later delete any directory the user already had at the mount point.
    created = not in_workspace and not target.exists()
    if created:
        target.mkdir(mode=0o755)
        target.chmod(0o755)
    try:
        # Only the supervisor can write this parent. Do not publish the tree
        # until every entry from the platform has been validated and written.
        with tempfile.TemporaryDirectory(dir=work.parent, prefix=".tasi-skills-") as staging:
            source = Path(staging)
            for name, files in (skills or {}).items():
                if not re.fullmatch(r"[A-Za-z0-9_.-]+", name) or name in {".", ".."}:
                    raise ValueError("Invalid skill name")
                if not isinstance(files, dict) or "SKILL.md" not in files:
                    raise ValueError("Missing skill manifest")
                folder = source / name
                folder.mkdir()
                for relative, content in files.items():
                    parts = relative.split("/")
                    if (len(parts) > 32 or
                            any(not p or p.startswith(".") or "\\" in p or ":" in p for p in parts)):
                        raise ValueError("Invalid skill file")
                    if isinstance(content, str):
                        payload = content.encode("utf-8")
                    elif isinstance(content, dict) and set(content) == {"base64"} and relative != "SKILL.md":
                        # Assets are opaque files. Never unpack them in the supervisor.
                        payload = base64.b64decode(content["base64"], validate=True)
                    else:
                        raise ValueError("Invalid skill content")
                    file = folder.joinpath(*parts)
                    file.parent.mkdir(parents=True, exist_ok=True)
                    with file.open("xb") as stream:
                        stream.write(payload)
                    file.chmod(0o555 if parts[0] == "scripts" and file.suffix in {".py", ".sh"} else 0o444)
            for directory, _, files in os.walk(source, topdown=False):
                if owner:
                    # A legacy runc root worker shares UID 0 with the
                    # supervisor. The supervisor's workspace owner owns its
                    # read-only skill snapshot instead.
                    for filename in files:
                        os.chown(Path(directory) / filename, owner, -1)
                    os.chown(directory, owner, -1)
                os.chmod(directory, 0o755)
            if not in_workspace:
                yield source
            else:
                identity = source.stat()
                source.rename(target)
                try:
                    yield target
                finally:
                    try:
                        current = target.lstat()
                    except FileNotFoundError:
                        pass
                    else:
                        # Workers have stopped. Preserve any user replacement.
                        if os.path.samestat(current, identity):
                            shutil.rmtree(target)
    finally:
        if created:
            target.rmdir()
