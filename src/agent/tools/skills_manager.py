
from pathlib import Path

import ast
import importlib.util
import os
import re
import shutil
import stat
import subprocess
import sys
import sysconfig
import tarfile
import tempfile
import zipfile
from collections import Counter
from typing import Any, Dict, List, Optional, Set

import yaml

from src.common.log import logger
from src.agent.tools.skill_tool import SkillTool
from src.agent.tools.workspace_paths import (
    get_builtin_resource_path,
    get_user_skills_path,
    is_within_directory,
    normalize_user_id,
    sync_user_resource_dir,
)

class SkillsManager:
    _instances: Dict[str, "SkillsManager"] = {}
    MAX_ARCHIVE_MEMBERS = 8192
    MAX_EXTRACTED_BYTES = 256 * 1024 * 1024
    @classmethod
    def get_instance(cls, user_id: Optional[str] = None, refresh: bool = False):
        """Get an instance of the given class."""
        try:
            cache_key = normalize_user_id(user_id)
            if refresh or cache_key not in cls._instances:
                cls._instances[cache_key] = cls(user_id=user_id)
            return cls._instances[cache_key]
        except TypeError:
            logger.debug("Cannot instantiate class %s without arguments", cls)
            return None

    def __init__(
        self,
        skills_path: Optional[str] = None,
        user_id: Optional[str] = None,
        *,
        catalog_only: bool = False,
    ):
        """
        Initialize SkillsManager.

        Args:
            skills_path: Directory for bundled skills. Defaults to resource/skills.
            catalog_only: Read the catalog without provisioning resources or preparing runtime instructions.
        """
        self.user_id = normalize_user_id(user_id)
        if skills_path:
            self.default_skills_path = Path(skills_path)
        else:
            self.default_skills_path = get_builtin_resource_path("skills")

        if catalog_only:
            self.workspace_skills_path = get_user_skills_path(self.user_id)
        else:
            self.workspace_skills_path = sync_user_resource_dir(self.user_id, "skills")
        self.skill_roots: List[Path] = []
        if self.workspace_skills_path is not None:
            self.skill_roots.append(self.workspace_skills_path)
        self.skill_roots.append(self.default_skills_path)

        self.skill_tools: List[SkillTool] = self.load_skills(catalog_only=catalog_only)

    @staticmethod
    def _dedupe_strings(values: List[str]) -> List[str]:
        seen: Set[str] = set()
        result: List[str] = []
        for value in values:
            normalized = str(value or "").strip()
            if not normalized or normalized in seen:
                continue
            seen.add(normalized)
            result.append(normalized)
        return result

    @staticmethod
    def _to_str_list(value: Any) -> List[str]:
        if isinstance(value, str):
            return [value]
        if isinstance(value, list):
            return [str(item).strip() for item in value if str(item).strip()]
        return []

    @staticmethod
    def _sanitize_dir_name(name: str) -> str:
        safe = re.sub(r"[^A-Za-z0-9._-]+", "-", str(name or "").strip()).strip("-.")
        return safe or "skill"

    def _ensure_workspace_skills_path(self) -> Path:
        workspace_path = sync_user_resource_dir(self.user_id, "skills")
        if workspace_path is None:
            raise ValueError("Workspace base_path is not configured; cannot upload skills")

        self.workspace_skills_path = workspace_path
        if workspace_path not in self.skill_roots:
            self.skill_roots.insert(0, workspace_path)
        return workspace_path

    def _safe_extract_zip(self, archive_path: Path, destination: Path) -> None:
        with zipfile.ZipFile(archive_path, "r") as zip_file:
            members = zip_file.infolist()
            if len(members) > self.MAX_ARCHIVE_MEMBERS or sum(item.file_size for item in members) > self.MAX_EXTRACTED_BYTES:
                raise ValueError("Skill archive exceeds the extracted size or file count limit")
            for member in members:
                if not member.filename:
                    continue
                target_path = (destination / member.filename).resolve()
                if stat.S_ISLNK(member.external_attr >> 16) or not is_within_directory(target_path, destination):
                    raise ValueError(f"Archive contains unsafe path: {member.filename}")
            zip_file.extractall(destination)

    def _safe_extract_tar(self, archive_path: Path, destination: Path) -> None:
        with tarfile.open(archive_path, "r:*") as tar_file:
            members = []
            total_size = 0
            for member in tar_file:
                if not member.name:
                    continue
                target_path = (destination / member.name).resolve()
                if not (member.isfile() or member.isdir()) or not is_within_directory(target_path, destination):
                    raise ValueError(f"Archive contains unsafe path: {member.name}")
                members.append(member)
                total_size += member.size
                if len(members) > self.MAX_ARCHIVE_MEMBERS or total_size > self.MAX_EXTRACTED_BYTES:
                    raise ValueError("Skill archive exceeds the extracted size or file count limit")
            tar_file.extractall(destination, members=members, filter="data")

    def _extract_archive(self, archive_path: Path, destination: Path) -> None:
        suffixes = [s.lower() for s in archive_path.suffixes]
        try:
            if archive_path.suffix.lower() == ".zip":
                self._safe_extract_zip(archive_path, destination)
                return
            if ".tar" in suffixes or archive_path.suffix.lower() in {".tgz", ".tbz", ".txz", ".gz", ".bz2", ".xz"}:
                self._safe_extract_tar(archive_path, destination)
                return
        except (zipfile.BadZipFile, tarfile.TarError, EOFError) as exc:
            raise ValueError("Invalid skill archive") from exc
        raise ValueError(f"Unsupported archive format: {archive_path.name}")

    @staticmethod
    def _collect_skill_directories(extract_root: Path, *, canonical_only: bool = False) -> List[Path]:
        root = extract_root.resolve()
        skill_dirs: set[Path] = set()
        for directory, directories, files in root.walk():
            if os.name == "nt":
                directories[:] = [name for name in directories if not (directory / name).is_junction()]
            for name in files:
                if (name != "SKILL.md" if canonical_only else name.lower() != "skill.md"):
                    continue
                candidate = directory / name
                try:
                    manifest_stat = candidate.lstat()
                except FileNotFoundError:
                    continue
                if stat.S_ISREG(manifest_stat.st_mode) and manifest_stat.st_nlink == 1:
                    skill_dirs.add(directory)
        return sorted(skill_dirs, key=str)

    @staticmethod
    def _normalize_skill_manifest_name(skill_dir: Path) -> None:
        canonical = skill_dir / "SKILL.md"
        if canonical.exists():
            return

        for candidate in skill_dir.iterdir():
            if candidate.is_file() and candidate.name.lower() == "skill.md":
                candidate.rename(canonical)
                return

    @staticmethod
    def _find_skill_manifest(skill_dir: Path) -> Optional[Path]:
        canonical = skill_dir / "SKILL.md"
        if canonical.exists() and canonical.is_file():
            return canonical

        for candidate in skill_dir.iterdir():
            if candidate.is_file() and candidate.name.lower() == "skill.md":
                return candidate
        return None

    @staticmethod
    def _strip_archive_extensions(filename: str) -> str:
        name = Path(str(filename or "")).name or "skill_archive"
        lower_name = name.lower()
        known_suffixes = [
            ".tar.gz",
            ".tar.bz2",
            ".tar.xz",
            ".tgz",
            ".tbz2",
            ".tbz",
            ".txz",
            ".zip",
            ".tar",
            ".gz",
            ".bz2",
            ".xz",
        ]
        for suffix in known_suffixes:
            if lower_name.endswith(suffix):
                base = name[: len(name) - len(suffix)]
                return base or "skill_archive"
        return Path(name).stem or "skill_archive"

    def _derive_upload_target_name(self, source_skill_dir: Path, extract_root: Path, archive_filename: str) -> str:
        manifest_path = self._find_skill_manifest(source_skill_dir)
        if manifest_path is not None:
            frontmatter = self._read_skill_frontmatter(manifest_path)
            manifest_name = str(frontmatter.get("name", "")).strip() if isinstance(frontmatter, dict) else ""
            if manifest_name:
                return self._sanitize_dir_name(manifest_name)

        if source_skill_dir.resolve() == extract_root.resolve():
            # SKILL.md is at archive root; use archive filename instead of tmp folder name.
            return self._sanitize_dir_name(self._strip_archive_extensions(archive_filename))

        return self._sanitize_dir_name(source_skill_dir.name or "skill")

    @staticmethod
    def _read_skill_frontmatter(skill_md_path: Path) -> Dict[str, Any]:
        try:
            content = skill_md_path.read_text(encoding="utf-8")
        except Exception:
            return {}

        match = re.match(r"^---\s*\n(.*?)\n---\s*\n?", content, re.DOTALL)
        if not match:
            return {}

        try:
            metadata = yaml.safe_load(match.group(1))
            return metadata if isinstance(metadata, dict) else {}
        except Exception:
            return {}

    @staticmethod
    def _read_skill_markdown(skill_md_path: Path) -> str:
        try:
            return skill_md_path.read_text(encoding="utf-8")
        except Exception:
            return ""

    def _extract_declared_dependencies(self, skill_md_path: Path) -> Dict[str, List[str]]:
        frontmatter = self._read_skill_frontmatter(skill_md_path)
        metadata = frontmatter.get("metadata", {}) if isinstance(frontmatter, dict) else {}
        openclaw = metadata.get("openclaw", {}) if isinstance(metadata, dict) else {}
        requires = openclaw.get("requires", {}) if isinstance(openclaw, dict) else {}

        bins = self._to_str_list(requires.get("bins")) if isinstance(requires, dict) else []
        pip_packages: List[str] = []
        npm_packages: List[str] = []
        if isinstance(requires, dict):
            for key in ["pip", "python", "python_packages", "pypi"]:
                pip_packages.extend(self._to_str_list(requires.get(key)))
            for key in ["npm", "node", "node_packages"]:
                npm_packages.extend(self._to_str_list(requires.get(key)))

        markdown = self._read_skill_markdown(skill_md_path)
        pip_cmds: List[str] = []
        npm_cmds: List[str] = []

        for line in markdown.splitlines():
            pip_match = re.search(r"\bpip(?:3)?\s+install\s+(.+)$", line.strip(), re.IGNORECASE)
            if pip_match:
                pip_cmds.extend(self._parse_install_packages(pip_match.group(1)))

            npm_match = re.search(r"\bnpm\s+install\s+(.+)$", line.strip(), re.IGNORECASE)
            if npm_match:
                npm_cmds.extend(self._parse_install_packages(npm_match.group(1)))

        return {
            "bins": self._dedupe_strings(bins),
            "pip_packages": self._dedupe_strings([*pip_packages, *pip_cmds]),
            "npm_packages": self._dedupe_strings([*npm_packages, *npm_cmds]),
        }

    @staticmethod
    def _parse_install_packages(command_tail: str) -> List[str]:
        packages: List[str] = []
        for token in re.split(r"\s+", str(command_tail or "").strip()):
            value = token.strip().strip("`'\"")
            if not value:
                continue
            if value.startswith("-"):
                continue
            if value in {"&&", "|", ";", "\\"}:
                break
            packages.append(value)
        return packages

    @staticmethod
    def _discover_local_python_modules(skill_dir: Path) -> Set[str]:
        local_modules: Set[str] = set()
        scripts_dir = skill_dir / "scripts"
        if not scripts_dir.exists():
            return local_modules

        for py_file in scripts_dir.rglob("*.py"):
            if not py_file.is_file():
                continue
            local_modules.add(py_file.stem)

        for init_file in scripts_dir.rglob("__init__.py"):
            if not init_file.is_file():
                continue
            local_modules.add(init_file.parent.name)

        return local_modules

    @staticmethod
    def _collect_python_imports(skill_dir: Path) -> Set[str]:
        imports: Set[str] = set()
        scripts_dir = skill_dir / "scripts"
        if not scripts_dir.exists():
            return imports

        for py_file in scripts_dir.rglob("*.py"):
            if not py_file.is_file():
                continue
            try:
                source = py_file.read_text(encoding="utf-8")
                tree = ast.parse(source, filename=str(py_file))
            except Exception:
                continue

            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        root = alias.name.split(".", 1)[0]
                        if root:
                            imports.add(root)
                elif isinstance(node, ast.ImportFrom):
                    if node.level and node.level > 0:
                        continue
                    module_name = (node.module or "").split(".", 1)[0]
                    if module_name:
                        imports.add(module_name)

        return imports

    @staticmethod
    def _is_stdlib_module(module_name: str) -> bool:
        top_level_module = (module_name or "").split(".", 1)[0]
        if not top_level_module:
            return False

        stdlib_modules = getattr(sys, "stdlib_module_names", set())
        if top_level_module in stdlib_modules:
            return True

        try:
            spec = importlib.util.find_spec(top_level_module)
        except Exception:
            return False

        if spec is None:
            return False
        if spec.origin in ("built-in", "frozen"):
            return True
        if not spec.origin:
            return False

        stdlib_path_raw = sysconfig.get_paths().get("stdlib", "")
        if not stdlib_path_raw:
            return False

        stdlib_path = Path(stdlib_path_raw).resolve()
        try:
            origin_path = Path(spec.origin).resolve()
            origin_path.relative_to(stdlib_path)
            return True
        except Exception:
            return False

    @staticmethod
    def _is_module_available(module_name: str) -> bool:
        try:
            return importlib.util.find_spec(module_name) is not None
        except Exception:
            return False

    @staticmethod
    def _normalize_python_package_name(module_name: str) -> str:
        package_map = {
            "cv2": "opencv-python",
            "PIL": "Pillow",
            "yaml": "PyYAML",
            "bs4": "beautifulsoup4",
            "sklearn": "scikit-learn",
        }
        return package_map.get(module_name, module_name)

    @staticmethod
    def _collect_requirements_files(skill_dir: Path) -> List[Path]:
        files: List[Path] = []
        for req_file in skill_dir.rglob("requirements*.txt"):
            if req_file.is_file() and "node_modules" not in req_file.parts:
                files.append(req_file)
        return sorted(files, key=lambda path: str(path))

    @staticmethod
    def _collect_package_json_dirs(skill_dir: Path) -> List[Path]:
        dirs: List[Path] = []
        for package_file in skill_dir.rglob("package.json"):
            if package_file.is_file() and "node_modules" not in package_file.parts:
                dirs.append(package_file.parent)

        deduped = sorted({str(path): path for path in dirs}.values(), key=lambda path: str(path))
        return deduped

    @staticmethod
    def _run_command(command: List[str], cwd: Optional[Path] = None) -> None:
        subprocess.check_call(command, cwd=str(cwd) if cwd else None)

    def _install_skill_dependencies(self, skill_dir: Path) -> Dict[str, Any]:
        from src.agent import vm
        from src.agent.sandbox import sandbox_service
        if vm.required(getattr(self, "user_id", "")) or sandbox_service.enabled():
            return {"installed_pip_packages": [], "failed_pip_packages": [], "installed_npm_directories": [],
                    "failed_npm_directories": [], "notice": "Dependencies must be installed inside the sandbox, not in the API process"}
        skill_md = skill_dir / "SKILL.md"
        declared = self._extract_declared_dependencies(skill_md)

        required_bins = declared.get("bins", [])
        missing_bins = [binary for binary in required_bins if shutil.which(binary) is None]

        report: Dict[str, Any] = {
            "required_bins": required_bins,
            "missing_bins": missing_bins,
            "requirements_files": [],
            "installed_pip_packages": [],
            "failed_pip_packages": [],
            "installed_npm_directories": [],
            "failed_npm_directories": [],
        }

        requirements_files = self._collect_requirements_files(skill_dir)
        for req_file in requirements_files:
            try:
                self._run_command([sys.executable, "-m", "pip", "install", "-r", str(req_file)])
                report["requirements_files"].append(str(req_file))
            except Exception as e:
                report["failed_pip_packages"].append(f"{req_file}: {e}")

        pip_candidates: List[str] = []
        pip_candidates.extend(declared.get("pip_packages", []))

        local_modules = self._discover_local_python_modules(skill_dir)
        python_imports = self._collect_python_imports(skill_dir)
        for module in sorted(python_imports):
            if module in local_modules:
                continue
            if self._is_stdlib_module(module):
                continue
            if self._is_module_available(module):
                continue
            pip_candidates.append(self._normalize_python_package_name(module))

        for package in self._dedupe_strings(pip_candidates):
            try:
                self._run_command([sys.executable, "-m", "pip", "install", package])
                report["installed_pip_packages"].append(package)
            except Exception as e:
                report["failed_pip_packages"].append(f"{package}: {e}")

        npm_dirs = self._collect_package_json_dirs(skill_dir)
        if npm_dirs and shutil.which("npm") is None:
            for npm_dir in npm_dirs:
                report["failed_npm_directories"].append(f"{npm_dir}: npm not found")
        else:
            for npm_dir in npm_dirs:
                try:
                    self._run_command(["npm", "install"], cwd=npm_dir)
                    report["installed_npm_directories"].append(str(npm_dir))
                except Exception as e:
                    report["failed_npm_directories"].append(f"{npm_dir}: {e}")

        for npm_package in self._dedupe_strings(declared.get("npm_packages", [])):
            if shutil.which("npm") is None:
                report["failed_npm_directories"].append(f"npm install {npm_package}: npm not found")
                continue
            try:
                self._run_command(["npm", "install", npm_package], cwd=skill_dir)
                report["installed_npm_directories"].append(f"{skill_dir} ({npm_package})")
            except Exception as e:
                report["failed_npm_directories"].append(f"npm install {npm_package}: {e}")

        return report

    def upload_skill_archive(self, archive_name: str, archive_bytes: bytes, *, install_dependencies: bool = True) -> Dict[str, Any]:
        if not archive_bytes:
            raise ValueError("Empty archive content")

        workspace_skills_path = self._ensure_workspace_skills_path()
        archive_filename = os.path.basename(str(archive_name or "")).strip() or "skill_archive.zip"

        uploaded_skills: List[str] = []
        dependency_reports: Dict[str, Any] = {}

        with tempfile.TemporaryDirectory(prefix="skill_upload_") as tmp_dir:
            tmp_root = Path(tmp_dir)
            archive_path = tmp_root / archive_filename
            archive_path.write_bytes(archive_bytes)

            extract_dir = tmp_root / "extracted"
            extract_dir.mkdir(parents=True, exist_ok=True)
            self._extract_archive(archive_path, extract_dir)

            skill_dirs = self._collect_skill_directories(extract_dir)
            if not skill_dirs:
                raise ValueError("No SKILL.md found in archive")

            for source_skill_dir in skill_dirs:
                self._normalize_skill_manifest_name(source_skill_dir)
                SkillTool.from_directory(source_skill_dir)

            used_target_names: Set[str] = set()
            for source_skill_dir in skill_dirs:
                target_name = self._derive_upload_target_name(
                    source_skill_dir=source_skill_dir,
                    extract_root=extract_dir,
                    archive_filename=archive_filename,
                )
                if target_name in used_target_names:
                    index = 2
                    while f"{target_name}-{index}" in used_target_names:
                        index += 1
                    target_name = f"{target_name}-{index}"
                used_target_names.add(target_name)

                target_skill_dir = workspace_skills_path / target_name
                if target_skill_dir.is_symlink() or target_skill_dir.is_junction():
                    raise PermissionError("The target skill directory cannot be a link")
                if target_skill_dir.exists():
                    shutil.rmtree(target_skill_dir)
                shutil.copytree(source_skill_dir, target_skill_dir)

                dependency_report = self._install_skill_dependencies(target_skill_dir) if install_dependencies else {
                    "skipped_reason": "Install skill dependencies inside the user's sandbox",
                }
                dependency_reports[target_name] = dependency_report
                uploaded_skills.append(target_name)

        self.skill_tools = self.load_skills()
        return {
            "uploaded_skills": uploaded_skills,
            "dependency_reports": dependency_reports,
        }

    @property
    def skills_path(self) -> Path:
        """Compatibility alias used by older callers."""
        return self.workspace_skills_path or self.default_skills_path

    def _load_skills_from_root(
        self, skills_root: Path, skip_names: Optional[set[str]] = None, *, catalog_only: bool = False,
    ) -> List[SkillTool]:
        if not skills_root.exists():
            logger.debug("Skills root not found: %s", skills_root)
            return []

        skill_tools: List[SkillTool] = []
        skip_names = skip_names or set()
        try:
            skill_dirs = self._collect_skill_directories(skills_root, canonical_only=catalog_only)
            # Old workspaces retain copies of previously shipped files. Match
            # the VM's outer-package selection without hiding distinct children.
            loaded: dict[Path, str] = {}
            for skill_dir in skill_dirs:
                try:
                    skill_tool = SkillTool.from_directory(skill_dir, catalog_only=catalog_only)
                    if skill_tool.name in skip_names:
                        continue
                    if any(loaded.get(parent) == skill_tool.name for parent in skill_dir.parents):
                        continue
                    loaded[skill_dir] = skill_tool.name
                    skill_tools.append(skill_tool)
                except Exception as e:
                    logger.error(f"Failed to load skill from {skill_dir}: {e}")
        except Exception as e:
            logger.error(f"Failed to load skills config from {skills_root}: {e}")
            return []

        return skill_tools

    def load_skills(self, *, catalog_only: bool = False) -> List[SkillTool]:
        """
        Load skills from the configuration file.
        """
        skill_tools = []
        workspace_skill_names = set()
        if self.workspace_skills_path is not None:
            workspace_skills = self._load_skills_from_root(self.workspace_skills_path, catalog_only=catalog_only)
            skill_tools.extend(workspace_skills)
            workspace_skill_names = {tool.name for tool in workspace_skills}

        skill_tools.extend(self._load_skills_from_root(
            self.default_skills_path, skip_names=workspace_skill_names, catalog_only=catalog_only,
        ))

        return skill_tools
    
    def get_skills(self, skill_names: List[str]=None) -> List[SkillTool]:
        """
        Get the list of loaded skill tools.
        """
        if skill_names:
            filtered_skills = [
                tool
                for tool in self.skill_tools
                if tool.name in skill_names
                or getattr(tool, "display_name", "") in skill_names
                or getattr(tool, "metadata", {}).get("name") in skill_names
            ]
            return filtered_skills
        
        return self.skill_tools
    
    def get_skills_names(self) -> List[str]:
        """
        Get the list of loaded skill names.
        """
        return [getattr(tool, "display_name", tool.name) for tool in self.skill_tools]

    def _skill_category(self, skill_dir: Path) -> str:
        for root in self.skill_roots:
            try:
                relative_dir = skill_dir.relative_to(root)
            except ValueError:
                continue

            parent = relative_dir.parent
            if str(parent) == ".":
                return "General"
            return parent.as_posix()

        return "General"

    def _build_skill_entries(self) -> Dict[str, Dict[str, Any]]:
        """Build UI-safe skill entries keyed by a unique display name."""
        labels = []
        for tool in self.skill_tools:
            metadata = tool.metadata.get("metadata")
            configured_label = metadata.get("display_name") if isinstance(metadata, dict) else None
            label = configured_label.strip() if isinstance(configured_label, str) else ""
            labels.append(label or tool.display_name)
        name_counts = Counter(labels)
        entries: Dict[str, Dict[str, Any]] = {}

        for tool, display_name in zip(self.skill_tools, labels):
            skill_dir = Path(getattr(tool, "_skill_dir", "") or "")
            skill_dir_str = str(skill_dir)
            skill_md = tool.catalog_manifest
            if skill_md is None:
                skill_md_file = skill_dir / "SKILL.md"
                skill_md = skill_md_file.read_text(encoding="utf-8", errors="replace") if skill_md_file.is_file() else ""
            if name_counts[display_name] > 1 and skill_dir_str:
                location = skill_dir.name
                for root in self.skill_roots:
                    try:
                        relative_dir = skill_dir.relative_to(root)
                        root_label = "workspace" if root == self.workspace_skills_path else "builtin"
                        location = f"{root_label}/{relative_dir.as_posix()}"
                        break
                    except ValueError:
                        continue
                display_name = f"{tool.name} [{location}]"

            entries[display_name] = {
                "display_name": display_name,
                "name": tool.name,
                "tool_name": tool.name,
                "description": tool.description,
                "parameters": tool.parameters,
                "execution": getattr(tool, "_execution", {}),
                "allowed_tools": tool.allowed_tools,
                "skill_dir": skill_dir_str,
                "skill_md": skill_md,
                "source": "workspace" if self.workspace_skills_path and skill_dir.is_relative_to(self.workspace_skills_path) else "builtin",
                "category": self._skill_category(skill_dir),
            }

        return entries

    def get_skills_details(self) -> Dict[str, Dict[str, Any]]:
        """Return serializable details for all loaded skills."""
        return self._build_skill_entries()

    def get_skill_display_names(self) -> List[str]:
        """Return the list of unique display names for skills."""
        return list(self._build_skill_entries().keys())

    def delete_skill(self, skill_dir: str) -> bool:
        """Delete a skill directory and reload the in-memory skill list."""
        target_path = Path(skill_dir)
        target_tool = next(
            (tool for tool in self.skill_tools if Path(getattr(tool, "_skill_dir", "") or "") == target_path),
            None,
        )
        if target_tool is None:
            return False

        skill_dir = getattr(target_tool, "_skill_dir", None)
        if skill_dir is None:
            raise FileNotFoundError(f"Skill directory not found for {target_path}")
        if not is_within_directory(Path(skill_dir), self.workspace_skills_path):
            raise PermissionError(f"Built-in skills are read-only and cannot be deleted: {skill_dir}")

        shutil.rmtree(skill_dir)
        self.skill_tools = self.load_skills()
        return True
    
