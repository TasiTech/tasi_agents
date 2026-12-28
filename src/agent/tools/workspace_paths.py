import os
import re
import shutil
from pathlib import Path
from typing import Dict, Iterable, Optional

from src.common.config import expand_runtime_path, g_config, get_runtime_root


def get_builtin_resource_path(*parts: str) -> Path:
    return get_runtime_root().joinpath("resource", *parts).resolve()


def guest_workspace_path(path: Path, root: Path | None) -> Path:
    """Canonicalize the legacy bind alias only inside the isolated worker."""
    if (root is not None and os.getenv("TASI_VM_WORKER") == "1"
            and path.is_relative_to("/workspace") and Path("/workspace").samefile(root)):
        return root / path.relative_to("/workspace")
    return path


def get_workspace_base_path() -> Optional[Path]:
    workspace_config = g_config.get("workspace", {}) if isinstance(g_config, dict) else {}
    base_path = workspace_config.get("base_path")
    if not base_path:
        return None

    resolved = expand_runtime_path(str(base_path))
    if not resolved.is_absolute():
        resolved = get_runtime_root() / resolved
    return resolved.resolve()


def normalize_user_id(user_id: Optional[str]) -> str:
    normalized = str(user_id or "default_user").strip() or "default_user"
    safe_name = re.sub(r"[^A-Za-z0-9._-]+", "_", normalized)
    safe_name = safe_name.strip("._-") or "default_user"
    return safe_name


def get_user_workspace_root(user_id: Optional[str], create: bool = False) -> Optional[Path]:
    base_path = get_workspace_base_path()
    if base_path is None:
        return None

    user_root = (base_path / normalize_user_id(user_id)).resolve()
    if create:
        user_root.mkdir(parents=True, exist_ok=True)
    return user_root


def get_user_workspace_subdir(user_id: Optional[str], *parts: str, create: bool = False) -> Optional[Path]:
    user_root = get_user_workspace_root(user_id=user_id, create=create)
    if user_root is None:
        return None

    target = user_root.joinpath(*parts).resolve()
    if create:
        target.mkdir(parents=True, exist_ok=True)
    return target


def _copy_missing_tree(source: Path, destination: Path) -> None:
    if not source.exists():
        return

    if source.is_file():
        if not destination.exists():
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, destination)
        return

    destination.mkdir(parents=True, exist_ok=True)
    for child in source.iterdir():
        if child.name in {"__pycache__", ".pytest_cache", "node_modules"}:
            continue
        target = destination / child.name
        if target.is_symlink() or target.is_junction():
            continue
        if child.is_dir():
            _copy_missing_tree(child, target)
        elif child.is_file() and not target.exists():
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(child, target)


def get_user_skills_path(user_id: Optional[str], *, create: bool = False) -> Optional[Path]:
    base = get_workspace_base_path()
    if base is None:
        return None
    owner = base / normalize_user_id(user_id)
    target = owner / "skills"
    if any(path.is_symlink() or path.is_junction() for path in (owner, target)):
        raise PermissionError("Personal skill directories cannot be links")
    if create:
        target.mkdir(parents=True, exist_ok=True)
    return target


def sync_user_resource_dir(user_id: Optional[str], resource_name: str, *, create: bool = True) -> Optional[Path]:
    if resource_name == "skills":
        target = get_user_skills_path(user_id, create=create)
    else:
        target = get_user_workspace_subdir(user_id, resource_name, create=create)
    if target is None:
        return None

    source = get_builtin_resource_path(resource_name)
    _copy_missing_tree(source, target)
    return target


def sync_user_resources(user_id: Optional[str], resource_names: Iterable[str] = ("agents", "skills", "mcps")) -> Dict[str, str]:
    synced: Dict[str, str] = {}
    for resource_name in resource_names:
        target = sync_user_resource_dir(user_id, resource_name)
        if target is not None:
            synced[resource_name] = str(target)
    return synced


def is_within_directory(target: Path, parent: Optional[Path]) -> bool:
    if parent is None:
        return False

    try:
        target.resolve().relative_to(parent.resolve())
        return True
    except ValueError:
        return False
