"""File operations execute inside the selected boundary, including symlink races."""
import asyncio
import inspect
import json
import sys
from pathlib import Path

from .service import sandbox_service
from . import file_pages, patches

SCRIPT = inspect.getsource(file_pages) + "\n" + inspect.getsource(patches) + r'''
import difflib, json, pathlib, sys
data = json.loads(sys.argv[1])
root = pathlib.Path.cwd().resolve()
path = (root / data['path']).resolve()
path.relative_to(root)
operation = data['operation']
truncated = False
if operation == 'read':
    content, truncated = read_page(path, data.get('start_line', 1), data.get('limit', 200))
elif operation == 'write':
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(data['content'], encoding='utf-8')
    content = 'Wrote ' + data['path']
elif operation == 'edit':
    old = path.read_text(encoding='utf-8')
    needle = data['old_text']
    if not needle or old.count(needle) != 1:
        raise ValueError('old_text must occur exactly once')
    new = old.replace(needle, data['new_text'], 1)
    path.write_text(new, encoding='utf-8')
    content = ''.join(difflib.unified_diff(old.splitlines(True), new.splitlines(True), fromfile=data['path'], tofile=data['path']))
elif operation == 'patch':
    apply_update(path, data['hunks'])
    content = 'Updated ' + data['path']
elif operation == 'list':
    content, truncated = list_page(path, data.get('offset', 0), data.get('limit', 100), data.get('pattern', '*'),
                                   directory_prefix='DIR ', file_prefix='FILE ')
else:
    raise ValueError('Invalid file operation')
print(json.dumps({'content': content, 'truncated': truncated}, ensure_ascii=False))
'''


async def execute_file_tool(user_id: str, operation: str, path: str, allowed_dir: Path | None = None, **payload):
    from src.agent.tools.base_tool import ToolResult
    root = sandbox_service.workspace(user_id)
    resolved = sandbox_service.resolve_path(user_id, path)
    if allowed_dir is not None and not resolved.is_relative_to(allowed_dir.resolve()):
        raise PermissionError("Path is outside the tool's allowed directory")
    relative = resolved.relative_to(root).as_posix()
    data = json.dumps({"operation": operation, "path": relative, **payload}, ensure_ascii=False)
    python = "python" if sandbox_service.execution_settings().mode == "docker" else sys.executable
    result = await asyncio.to_thread(sandbox_service.run, user_id, [python, "-c", SCRIPT, data], root)
    if result["error"] or result["returncode"] != 0:
        return ToolResult(success=False, error=result["error"] or result["stderr"])
    from .files import artifact_text
    output = json.loads(result["stdout"])
    return ToolResult(success=True, content=output["content"] + artifact_text(result), truncated=output.get("truncated", False))
