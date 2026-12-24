"""Exact context updates for a single existing workspace file."""

import os
import stat
from bisect import bisect_left
from pathlib import Path
from tempfile import NamedTemporaryFile


def parse_update_patch(patch):
    if not isinstance(patch, str) or len(patch.encode()) > 60 * 1024:
        raise ValueError("Patch exceeds the 60 KiB limit")
    lines = patch.splitlines()
    header = "*** Update File: "
    if (len(lines) < 5 or lines[0] != "*** Begin Patch" or not lines[1].startswith(header)
            or lines[-1] != "*** End Patch"):
        raise ValueError("Provide one Update File patch for an existing file")
    path = lines[1][len(header):].strip()
    if not path:
        raise ValueError("Patch needs a workspace file path")
    hunks = []
    index = 2
    end = len(lines) - 1
    while index < end:
        line = lines[index]
        if line != "@@" and not line.startswith("@@ "):
            raise ValueError("Start each patch hunk with @@ and optional exact anchor text")
        anchor = line[3:] if line.startswith("@@ ") else ""
        index += 1
        before, after = [], []
        changed = False
        while index < end and lines[index][:1] in {" ", "-", "+"}:
            marker, value = lines[index][0], lines[index][1:]
            if marker != "+":
                before.append(value)
            if marker != "-":
                after.append(value)
            changed = changed or marker != " "
            index += 1
        eof = index == end - 1 and lines[index] == "*** End of File"
        if eof:
            index += 1
        if not before or not changed:
            raise ValueError("Every hunk needs existing context and at least one edit")
        hunks.append((anchor, before, after, eof))
    return path, hunks


def _file_version(info):
    return info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns


def apply_update(path, hunks):
    path = Path(path)
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0) | getattr(os, "O_BINARY", 0)
    with os.fdopen(os.open(path, flags), "rb") as stream:
        info = os.fstat(stream.fileno())
        if not stat.S_ISREG(info.st_mode) or info.st_size > 1024**2:
            raise ValueError("Only regular UTF-8 files at most 1 MiB can be patched")
        data = stream.read(1024**2 + 1)
    if len(data) > 1024**2:
        raise ValueError("File exceeds the patch size limit")
    bom = data.startswith(b"\xef\xbb\xbf")
    text = data.decode("utf-8-sig")
    newline = "\r\n" if "\r\n" in text else "\n"
    text = text.replace("\r\n", "\n")
    if "\r" in text or (newline == "\r\n" and b"\n" in data.replace(b"\r\n", b"")):
        raise ValueError("File must have consistent line endings")
    lines = text.split("\n")
    trailing_newline = text.endswith("\n")
    if trailing_newline:
        lines.pop()

    # Include newline sentinels so the search matches whole lines, including
    # the first and last. String search avoids rescanning long repeated hunks.
    indexed = "\n" + "\n".join(lines) + "\n"
    offsets = [0]
    for line in lines:
        offsets.append(offsets[-1] + len(line) + 1)

    result = []
    cursor = 0
    for number, (anchor, before, after, eof) in enumerate(hunks, start=1):
        first = cursor
        if anchor:
            try:
                first = lines.index(anchor, cursor) + 1
            except ValueError:
                raise ValueError(f"Patch hunk {number} anchor was not found") from None
        needle = "\n" + "\n".join(before) + "\n"
        if eof:
            offset = len(indexed) - len(needle) if indexed.endswith(needle) else -1
        else:
            offset = indexed.find(needle, offsets[first])
            if offset >= 0 and indexed.find(needle, offset + 1) >= 0:
                offset = -1
        if offset < offsets[first]:
            raise ValueError(f"Patch hunk {number} context must match exactly once")
        start = bisect_left(offsets, offset)
        result.extend(lines[cursor:start])
        result.extend(after)
        cursor = start + len(before)
    result.extend(lines[cursor:])
    updated = newline.join(result) + (newline if trailing_newline and result else "")

    temporary = None
    try:
        with NamedTemporaryFile(dir=path.parent, prefix=".patch-", delete=False) as out:
            temporary = Path(out.name)
            out.write(updated.encode("utf-8-sig" if bom else "utf-8"))
        temporary.chmod(stat.S_IMODE(info.st_mode))
        if _file_version(path.stat()) != _file_version(info):
            raise ValueError("File changed while preparing the patch. Read it again before retrying")
        os.replace(temporary, path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)
