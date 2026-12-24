"""Size-limited reads, also used by the standalone sandbox file command."""
from fnmatch import fnmatchcase
import os
import stat


def read_page(path, start_line=1, limit=200):
    if type(start_line) is not int or not 1 <= start_line <= 100_000 or type(limit) is not int or not 1 <= limit <= 500:
        raise ValueError("start_line must be 1–100000 and limit must be 1–500")
    lines = []
    size = scanned = 0
    fd = os.open(path, os.O_RDONLY | getattr(os, "O_BINARY", 0) | getattr(os, "O_NONBLOCK", 0))
    with os.fdopen(fd, "rb") as stream:
        if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):
            raise ValueError("Expected a regular file")
        for number in range(1, start_line + limit + 1):
            raw = stream.readline(32 * 1024 + 1)
            if not raw:
                return "".join(lines), False
            scanned += len(raw)
            if scanned > 8 * 1024 * 1024:
                raise ValueError("Requested line is beyond the 8 MiB scan limit")
            if number >= start_line and lines and (number == start_line + limit or size + len(raw) > 32 * 1024):
                return "".join(lines) + f"\n[More available. Read from start_line={number}.]", True
            if len(raw) > 32 * 1024:
                raise ValueError("A line exceeds 32 KiB. Use Python to read a byte range.")
            if number >= start_line:
                lines.append(raw.decode("utf-8").replace("\r\n", "\n"))
                size += len(raw)
    return "".join(lines), False


def list_page(path, offset=0, limit=100, pattern="*", *, directory_prefix="📁 ", file_prefix="📄 "):
    if (type(offset) is not int or not 0 <= offset <= 10_000 or type(limit) is not int or not 1 <= limit <= 200
            or not isinstance(pattern, str) or len(pattern) > 256):
        raise ValueError("Invalid directory page or glob")
    items = []
    with os.scandir(path) as entries:
        for index, item in enumerate(entries):
            if index >= 10_000:
                raise ValueError("Directory exceeds the 10000 entry limit. Use search_files or a smaller directory.")
            if fnmatchcase(item.name, pattern):
                items.append((item.name, item.is_dir(follow_symlinks=False)))
    page = sorted(items)[offset:offset + limit]
    content = "\n".join((directory_prefix if is_dir else file_prefix) + name for name, is_dir in page)
    truncated = offset + limit < len(items)
    if truncated:
        content += f"\n[More available. List from offset={offset + limit}.]"
    return content, truncated
