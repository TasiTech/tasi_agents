from __future__ import annotations

from test.unit_generated._helpers import (
    assert_behavior_negative,
    assert_behavior_positive,
    assert_function_count_snapshot,
    assert_function_snapshot,
    assert_module_importable,
    assert_source_compilable,
    assert_symbol_snapshot,
)

MODULE_PATH = "src.agent.tools.skills_manager"
SOURCE_FILE = "src/agent/tools/skills_manager.py"
EXPECTED_TOP_LEVEL_SYMBOLS = ['SkillsManager']
EXPECTED_FUNCTION_SNAPSHOTS = [{'qualname': 'SkillsManager.get_instance', 'is_async': False, 'signature': '(cls, user_id: Optional[str] = None, refresh: bool = False)', 'occurrence': 1}, {'qualname': 'SkillsManager.__init__', 'is_async': False, 'signature': '(self, skills_path: Optional[str] = None, user_id: Optional[str] = None)', 'occurrence': 1}, {'qualname': 'SkillsManager._dedupe_strings', 'is_async': False, 'signature': '(values: List[str]) -> List[str]', 'occurrence': 1}, {'qualname': 'SkillsManager._to_str_list', 'is_async': False, 'signature': '(value: Any) -> List[str]', 'occurrence': 1}, {'qualname': 'SkillsManager._sanitize_dir_name', 'is_async': False, 'signature': '(name: str) -> str', 'occurrence': 1}, {'qualname': 'SkillsManager._ensure_workspace_skills_path', 'is_async': False, 'signature': '(self) -> Path', 'occurrence': 1}, {'qualname': 'SkillsManager._safe_extract_zip', 'is_async': False, 'signature': '(self, archive_path: Path, destination: Path) -> None', 'occurrence': 1}, {'qualname': 'SkillsManager._safe_extract_tar', 'is_async': False, 'signature': '(self, archive_path: Path, destination: Path) -> None', 'occurrence': 1}, {'qualname': 'SkillsManager._extract_archive', 'is_async': False, 'signature': '(self, archive_path: Path, destination: Path) -> None', 'occurrence': 1}, {'qualname': 'SkillsManager._collect_skill_directories', 'is_async': False, 'signature': '(extract_root: Path) -> List[Path]', 'occurrence': 1}, {'qualname': 'SkillsManager._normalize_skill_manifest_name', 'is_async': False, 'signature': '(skill_dir: Path) -> None', 'occurrence': 1}, {'qualname': 'SkillsManager._find_skill_manifest', 'is_async': False, 'signature': '(skill_dir: Path) -> Optional[Path]', 'occurrence': 1}, {'qualname': 'SkillsManager._strip_archive_extensions', 'is_async': False, 'signature': '(filename: str) -> str', 'occurrence': 1}, {'qualname': 'SkillsManager._derive_upload_target_name', 'is_async': False, 'signature': '(self, source_skill_dir: Path, extract_root: Path, archive_filename: str) -> str', 'occurrence': 1}, {'qualname': 'SkillsManager._read_skill_frontmatter', 'is_async': False, 'signature': '(skill_md_path: Path) -> Dict[str, Any]', 'occurrence': 1}, {'qualname': 'SkillsManager._read_skill_markdown', 'is_async': False, 'signature': '(skill_md_path: Path) -> str', 'occurrence': 1}, {'qualname': 'SkillsManager._extract_declared_dependencies', 'is_async': False, 'signature': '(self, skill_md_path: Path) -> Dict[str, List[str]]', 'occurrence': 1}, {'qualname': 'SkillsManager._parse_install_packages', 'is_async': False, 'signature': '(command_tail: str) -> List[str]', 'occurrence': 1}, {'qualname': 'SkillsManager._discover_local_python_modules', 'is_async': False, 'signature': '(skill_dir: Path) -> Set[str]', 'occurrence': 1}, {'qualname': 'SkillsManager._collect_python_imports', 'is_async': False, 'signature': '(skill_dir: Path) -> Set[str]', 'occurrence': 1}, {'qualname': 'SkillsManager._is_stdlib_module', 'is_async': False, 'signature': '(module_name: str) -> bool', 'occurrence': 1}, {'qualname': 'SkillsManager._is_module_available', 'is_async': False, 'signature': '(module_name: str) -> bool', 'occurrence': 1}, {'qualname': 'SkillsManager._normalize_python_package_name', 'is_async': False, 'signature': '(module_name: str) -> str', 'occurrence': 1}, {'qualname': 'SkillsManager._collect_requirements_files', 'is_async': False, 'signature': '(skill_dir: Path) -> List[Path]', 'occurrence': 1}, {'qualname': 'SkillsManager._collect_package_json_dirs', 'is_async': False, 'signature': '(skill_dir: Path) -> List[Path]', 'occurrence': 1}, {'qualname': 'SkillsManager._run_command', 'is_async': False, 'signature': '(command: List[str], cwd: Optional[Path] = None) -> None', 'occurrence': 1}, {'qualname': 'SkillsManager._install_skill_dependencies', 'is_async': False, 'signature': '(self, skill_dir: Path) -> Dict[str, Any]', 'occurrence': 1}, {'qualname': 'SkillsManager.upload_skill_archive', 'is_async': False, 'signature': '(self, archive_name: str, archive_bytes: bytes) -> Dict[str, Any]', 'occurrence': 1}, {'qualname': 'SkillsManager.skills_path', 'is_async': False, 'signature': '(self) -> Path', 'occurrence': 1}, {'qualname': 'SkillsManager._load_skills_from_root', 'is_async': False, 'signature': '(self, skills_root: Path, skip_names: Optional[set[str]] = None) -> List[SkillTool]', 'occurrence': 1}, {'qualname': 'SkillsManager.load_skills', 'is_async': False, 'signature': '(self) -> List[SkillTool]', 'occurrence': 1}, {'qualname': 'SkillsManager.get_skills', 'is_async': False, 'signature': '(self, skill_names: List[str] = None) -> List[SkillTool]', 'occurrence': 1}, {'qualname': 'SkillsManager.get_skills_names', 'is_async': False, 'signature': '(self) -> List[str]', 'occurrence': 1}, {'qualname': 'SkillsManager._build_skill_entries', 'is_async': False, 'signature': '(self) -> Dict[str, Dict[str, Any]]', 'occurrence': 1}, {'qualname': 'SkillsManager.get_skills_details', 'is_async': False, 'signature': '(self) -> Dict[str, Dict[str, Any]]', 'occurrence': 1}, {'qualname': 'SkillsManager.get_skill_display_names', 'is_async': False, 'signature': '(self) -> List[str]', 'occurrence': 1}, {'qualname': 'SkillsManager.delete_skill', 'is_async': False, 'signature': '(self, skill_dir: str) -> bool', 'occurrence': 1}]


def test_source_compilable() -> None:
    assert_source_compilable(SOURCE_FILE)


def test_top_level_symbols_snapshot() -> None:
    assert_symbol_snapshot(SOURCE_FILE, EXPECTED_TOP_LEVEL_SYMBOLS)


def test_function_count_snapshot() -> None:
    assert_function_count_snapshot(SOURCE_FILE, len(EXPECTED_FUNCTION_SNAPSHOTS))


def test_module_importable() -> None:
    assert_module_importable(MODULE_PATH)



def test_function_snapshot__0001_skillsmanager_get_instance() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SkillsManager.get_instance', {'qualname': 'SkillsManager.get_instance', 'is_async': False, 'signature': '(cls, user_id: Optional[str] = None, refresh: bool = False)', 'occurrence': 1})


def test_behavior_positive_1__0001_skillsmanager_get_instance() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager.get_instance', 'is_async': False, 'signature': '(cls, user_id: Optional[str] = None, refresh: bool = False)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0001_skillsmanager_get_instance() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager.get_instance', 'is_async': False, 'signature': '(cls, user_id: Optional[str] = None, refresh: bool = False)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0001_skillsmanager_get_instance() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager.get_instance', 'is_async': False, 'signature': '(cls, user_id: Optional[str] = None, refresh: bool = False)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0001_skillsmanager_get_instance() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager.get_instance', 'is_async': False, 'signature': '(cls, user_id: Optional[str] = None, refresh: bool = False)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0002_skillsmanager___init() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SkillsManager.__init__', {'qualname': 'SkillsManager.__init__', 'is_async': False, 'signature': '(self, skills_path: Optional[str] = None, user_id: Optional[str] = None)', 'occurrence': 1})


def test_behavior_positive_1__0002_skillsmanager___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager.__init__', 'is_async': False, 'signature': '(self, skills_path: Optional[str] = None, user_id: Optional[str] = None)', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0002_skillsmanager___init() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager.__init__', 'is_async': False, 'signature': '(self, skills_path: Optional[str] = None, user_id: Optional[str] = None)', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0002_skillsmanager___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager.__init__', 'is_async': False, 'signature': '(self, skills_path: Optional[str] = None, user_id: Optional[str] = None)', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0002_skillsmanager___init() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager.__init__', 'is_async': False, 'signature': '(self, skills_path: Optional[str] = None, user_id: Optional[str] = None)', 'occurrence': 1}, variant=2)


def test_function_snapshot__0003_skillsmanager__dedupe_strings() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SkillsManager._dedupe_strings', {'qualname': 'SkillsManager._dedupe_strings', 'is_async': False, 'signature': '(values: List[str]) -> List[str]', 'occurrence': 1})


def test_behavior_positive_1__0003_skillsmanager__dedupe_strings() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._dedupe_strings', 'is_async': False, 'signature': '(values: List[str]) -> List[str]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0003_skillsmanager__dedupe_strings() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._dedupe_strings', 'is_async': False, 'signature': '(values: List[str]) -> List[str]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0003_skillsmanager__dedupe_strings() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._dedupe_strings', 'is_async': False, 'signature': '(values: List[str]) -> List[str]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0003_skillsmanager__dedupe_strings() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._dedupe_strings', 'is_async': False, 'signature': '(values: List[str]) -> List[str]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0004_skillsmanager__to_str_list() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SkillsManager._to_str_list', {'qualname': 'SkillsManager._to_str_list', 'is_async': False, 'signature': '(value: Any) -> List[str]', 'occurrence': 1})


def test_behavior_positive_1__0004_skillsmanager__to_str_list() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._to_str_list', 'is_async': False, 'signature': '(value: Any) -> List[str]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0004_skillsmanager__to_str_list() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._to_str_list', 'is_async': False, 'signature': '(value: Any) -> List[str]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0004_skillsmanager__to_str_list() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._to_str_list', 'is_async': False, 'signature': '(value: Any) -> List[str]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0004_skillsmanager__to_str_list() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._to_str_list', 'is_async': False, 'signature': '(value: Any) -> List[str]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0005_skillsmanager__sanitize_dir_name() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SkillsManager._sanitize_dir_name', {'qualname': 'SkillsManager._sanitize_dir_name', 'is_async': False, 'signature': '(name: str) -> str', 'occurrence': 1})


def test_behavior_positive_1__0005_skillsmanager__sanitize_dir_name() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._sanitize_dir_name', 'is_async': False, 'signature': '(name: str) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0005_skillsmanager__sanitize_dir_name() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._sanitize_dir_name', 'is_async': False, 'signature': '(name: str) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0005_skillsmanager__sanitize_dir_name() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._sanitize_dir_name', 'is_async': False, 'signature': '(name: str) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0005_skillsmanager__sanitize_dir_name() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._sanitize_dir_name', 'is_async': False, 'signature': '(name: str) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0006_skillsmanager__ensure_workspace_skills_path() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SkillsManager._ensure_workspace_skills_path', {'qualname': 'SkillsManager._ensure_workspace_skills_path', 'is_async': False, 'signature': '(self) -> Path', 'occurrence': 1})


def test_behavior_positive_1__0006_skillsmanager__ensure_workspace_skills_path() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._ensure_workspace_skills_path', 'is_async': False, 'signature': '(self) -> Path', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0006_skillsmanager__ensure_workspace_skills_path() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._ensure_workspace_skills_path', 'is_async': False, 'signature': '(self) -> Path', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0006_skillsmanager__ensure_workspace_skills_path() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._ensure_workspace_skills_path', 'is_async': False, 'signature': '(self) -> Path', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0006_skillsmanager__ensure_workspace_skills_path() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._ensure_workspace_skills_path', 'is_async': False, 'signature': '(self) -> Path', 'occurrence': 1}, variant=2)


def test_function_snapshot__0007_skillsmanager__safe_extract_zip() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SkillsManager._safe_extract_zip', {'qualname': 'SkillsManager._safe_extract_zip', 'is_async': False, 'signature': '(self, archive_path: Path, destination: Path) -> None', 'occurrence': 1})


def test_behavior_positive_1__0007_skillsmanager__safe_extract_zip() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._safe_extract_zip', 'is_async': False, 'signature': '(self, archive_path: Path, destination: Path) -> None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0007_skillsmanager__safe_extract_zip() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._safe_extract_zip', 'is_async': False, 'signature': '(self, archive_path: Path, destination: Path) -> None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0007_skillsmanager__safe_extract_zip() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._safe_extract_zip', 'is_async': False, 'signature': '(self, archive_path: Path, destination: Path) -> None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0007_skillsmanager__safe_extract_zip() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._safe_extract_zip', 'is_async': False, 'signature': '(self, archive_path: Path, destination: Path) -> None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0008_skillsmanager__safe_extract_tar() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SkillsManager._safe_extract_tar', {'qualname': 'SkillsManager._safe_extract_tar', 'is_async': False, 'signature': '(self, archive_path: Path, destination: Path) -> None', 'occurrence': 1})


def test_behavior_positive_1__0008_skillsmanager__safe_extract_tar() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._safe_extract_tar', 'is_async': False, 'signature': '(self, archive_path: Path, destination: Path) -> None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0008_skillsmanager__safe_extract_tar() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._safe_extract_tar', 'is_async': False, 'signature': '(self, archive_path: Path, destination: Path) -> None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0008_skillsmanager__safe_extract_tar() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._safe_extract_tar', 'is_async': False, 'signature': '(self, archive_path: Path, destination: Path) -> None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0008_skillsmanager__safe_extract_tar() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._safe_extract_tar', 'is_async': False, 'signature': '(self, archive_path: Path, destination: Path) -> None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0009_skillsmanager__extract_archive() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SkillsManager._extract_archive', {'qualname': 'SkillsManager._extract_archive', 'is_async': False, 'signature': '(self, archive_path: Path, destination: Path) -> None', 'occurrence': 1})


def test_behavior_positive_1__0009_skillsmanager__extract_archive() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._extract_archive', 'is_async': False, 'signature': '(self, archive_path: Path, destination: Path) -> None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0009_skillsmanager__extract_archive() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._extract_archive', 'is_async': False, 'signature': '(self, archive_path: Path, destination: Path) -> None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0009_skillsmanager__extract_archive() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._extract_archive', 'is_async': False, 'signature': '(self, archive_path: Path, destination: Path) -> None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0009_skillsmanager__extract_archive() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._extract_archive', 'is_async': False, 'signature': '(self, archive_path: Path, destination: Path) -> None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0010_skillsmanager__collect_skill_directories() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SkillsManager._collect_skill_directories', {'qualname': 'SkillsManager._collect_skill_directories', 'is_async': False, 'signature': '(extract_root: Path) -> List[Path]', 'occurrence': 1})


def test_behavior_positive_1__0010_skillsmanager__collect_skill_directories() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._collect_skill_directories', 'is_async': False, 'signature': '(extract_root: Path) -> List[Path]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0010_skillsmanager__collect_skill_directories() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._collect_skill_directories', 'is_async': False, 'signature': '(extract_root: Path) -> List[Path]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0010_skillsmanager__collect_skill_directories() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._collect_skill_directories', 'is_async': False, 'signature': '(extract_root: Path) -> List[Path]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0010_skillsmanager__collect_skill_directories() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._collect_skill_directories', 'is_async': False, 'signature': '(extract_root: Path) -> List[Path]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0011_skillsmanager__normalize_skill_manifest_name() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SkillsManager._normalize_skill_manifest_name', {'qualname': 'SkillsManager._normalize_skill_manifest_name', 'is_async': False, 'signature': '(skill_dir: Path) -> None', 'occurrence': 1})


def test_behavior_positive_1__0011_skillsmanager__normalize_skill_manifest_name() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._normalize_skill_manifest_name', 'is_async': False, 'signature': '(skill_dir: Path) -> None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0011_skillsmanager__normalize_skill_manifest_name() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._normalize_skill_manifest_name', 'is_async': False, 'signature': '(skill_dir: Path) -> None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0011_skillsmanager__normalize_skill_manifest_name() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._normalize_skill_manifest_name', 'is_async': False, 'signature': '(skill_dir: Path) -> None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0011_skillsmanager__normalize_skill_manifest_name() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._normalize_skill_manifest_name', 'is_async': False, 'signature': '(skill_dir: Path) -> None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0012_skillsmanager__find_skill_manifest() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SkillsManager._find_skill_manifest', {'qualname': 'SkillsManager._find_skill_manifest', 'is_async': False, 'signature': '(skill_dir: Path) -> Optional[Path]', 'occurrence': 1})


def test_behavior_positive_1__0012_skillsmanager__find_skill_manifest() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._find_skill_manifest', 'is_async': False, 'signature': '(skill_dir: Path) -> Optional[Path]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0012_skillsmanager__find_skill_manifest() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._find_skill_manifest', 'is_async': False, 'signature': '(skill_dir: Path) -> Optional[Path]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0012_skillsmanager__find_skill_manifest() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._find_skill_manifest', 'is_async': False, 'signature': '(skill_dir: Path) -> Optional[Path]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0012_skillsmanager__find_skill_manifest() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._find_skill_manifest', 'is_async': False, 'signature': '(skill_dir: Path) -> Optional[Path]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0013_skillsmanager__strip_archive_extensions() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SkillsManager._strip_archive_extensions', {'qualname': 'SkillsManager._strip_archive_extensions', 'is_async': False, 'signature': '(filename: str) -> str', 'occurrence': 1})


def test_behavior_positive_1__0013_skillsmanager__strip_archive_extensions() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._strip_archive_extensions', 'is_async': False, 'signature': '(filename: str) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0013_skillsmanager__strip_archive_extensions() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._strip_archive_extensions', 'is_async': False, 'signature': '(filename: str) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0013_skillsmanager__strip_archive_extensions() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._strip_archive_extensions', 'is_async': False, 'signature': '(filename: str) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0013_skillsmanager__strip_archive_extensions() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._strip_archive_extensions', 'is_async': False, 'signature': '(filename: str) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0014_skillsmanager__derive_upload_target_name() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SkillsManager._derive_upload_target_name', {'qualname': 'SkillsManager._derive_upload_target_name', 'is_async': False, 'signature': '(self, source_skill_dir: Path, extract_root: Path, archive_filename: str) -> str', 'occurrence': 1})


def test_behavior_positive_1__0014_skillsmanager__derive_upload_target_name() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._derive_upload_target_name', 'is_async': False, 'signature': '(self, source_skill_dir: Path, extract_root: Path, archive_filename: str) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0014_skillsmanager__derive_upload_target_name() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._derive_upload_target_name', 'is_async': False, 'signature': '(self, source_skill_dir: Path, extract_root: Path, archive_filename: str) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0014_skillsmanager__derive_upload_target_name() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._derive_upload_target_name', 'is_async': False, 'signature': '(self, source_skill_dir: Path, extract_root: Path, archive_filename: str) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0014_skillsmanager__derive_upload_target_name() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._derive_upload_target_name', 'is_async': False, 'signature': '(self, source_skill_dir: Path, extract_root: Path, archive_filename: str) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0015_skillsmanager__read_skill_frontmatter() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SkillsManager._read_skill_frontmatter', {'qualname': 'SkillsManager._read_skill_frontmatter', 'is_async': False, 'signature': '(skill_md_path: Path) -> Dict[str, Any]', 'occurrence': 1})


def test_behavior_positive_1__0015_skillsmanager__read_skill_frontmatter() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._read_skill_frontmatter', 'is_async': False, 'signature': '(skill_md_path: Path) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0015_skillsmanager__read_skill_frontmatter() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._read_skill_frontmatter', 'is_async': False, 'signature': '(skill_md_path: Path) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0015_skillsmanager__read_skill_frontmatter() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._read_skill_frontmatter', 'is_async': False, 'signature': '(skill_md_path: Path) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0015_skillsmanager__read_skill_frontmatter() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._read_skill_frontmatter', 'is_async': False, 'signature': '(skill_md_path: Path) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0016_skillsmanager__read_skill_markdown() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SkillsManager._read_skill_markdown', {'qualname': 'SkillsManager._read_skill_markdown', 'is_async': False, 'signature': '(skill_md_path: Path) -> str', 'occurrence': 1})


def test_behavior_positive_1__0016_skillsmanager__read_skill_markdown() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._read_skill_markdown', 'is_async': False, 'signature': '(skill_md_path: Path) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0016_skillsmanager__read_skill_markdown() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._read_skill_markdown', 'is_async': False, 'signature': '(skill_md_path: Path) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0016_skillsmanager__read_skill_markdown() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._read_skill_markdown', 'is_async': False, 'signature': '(skill_md_path: Path) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0016_skillsmanager__read_skill_markdown() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._read_skill_markdown', 'is_async': False, 'signature': '(skill_md_path: Path) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0017_skillsmanager__extract_declared_dependencies() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SkillsManager._extract_declared_dependencies', {'qualname': 'SkillsManager._extract_declared_dependencies', 'is_async': False, 'signature': '(self, skill_md_path: Path) -> Dict[str, List[str]]', 'occurrence': 1})


def test_behavior_positive_1__0017_skillsmanager__extract_declared_dependencies() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._extract_declared_dependencies', 'is_async': False, 'signature': '(self, skill_md_path: Path) -> Dict[str, List[str]]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0017_skillsmanager__extract_declared_dependencies() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._extract_declared_dependencies', 'is_async': False, 'signature': '(self, skill_md_path: Path) -> Dict[str, List[str]]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0017_skillsmanager__extract_declared_dependencies() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._extract_declared_dependencies', 'is_async': False, 'signature': '(self, skill_md_path: Path) -> Dict[str, List[str]]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0017_skillsmanager__extract_declared_dependencies() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._extract_declared_dependencies', 'is_async': False, 'signature': '(self, skill_md_path: Path) -> Dict[str, List[str]]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0018_skillsmanager__parse_install_packages() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SkillsManager._parse_install_packages', {'qualname': 'SkillsManager._parse_install_packages', 'is_async': False, 'signature': '(command_tail: str) -> List[str]', 'occurrence': 1})


def test_behavior_positive_1__0018_skillsmanager__parse_install_packages() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._parse_install_packages', 'is_async': False, 'signature': '(command_tail: str) -> List[str]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0018_skillsmanager__parse_install_packages() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._parse_install_packages', 'is_async': False, 'signature': '(command_tail: str) -> List[str]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0018_skillsmanager__parse_install_packages() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._parse_install_packages', 'is_async': False, 'signature': '(command_tail: str) -> List[str]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0018_skillsmanager__parse_install_packages() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._parse_install_packages', 'is_async': False, 'signature': '(command_tail: str) -> List[str]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0019_skillsmanager__discover_local_python_modules() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SkillsManager._discover_local_python_modules', {'qualname': 'SkillsManager._discover_local_python_modules', 'is_async': False, 'signature': '(skill_dir: Path) -> Set[str]', 'occurrence': 1})


def test_behavior_positive_1__0019_skillsmanager__discover_local_python_modules() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._discover_local_python_modules', 'is_async': False, 'signature': '(skill_dir: Path) -> Set[str]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0019_skillsmanager__discover_local_python_modules() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._discover_local_python_modules', 'is_async': False, 'signature': '(skill_dir: Path) -> Set[str]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0019_skillsmanager__discover_local_python_modules() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._discover_local_python_modules', 'is_async': False, 'signature': '(skill_dir: Path) -> Set[str]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0019_skillsmanager__discover_local_python_modules() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._discover_local_python_modules', 'is_async': False, 'signature': '(skill_dir: Path) -> Set[str]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0020_skillsmanager__collect_python_imports() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SkillsManager._collect_python_imports', {'qualname': 'SkillsManager._collect_python_imports', 'is_async': False, 'signature': '(skill_dir: Path) -> Set[str]', 'occurrence': 1})


def test_behavior_positive_1__0020_skillsmanager__collect_python_imports() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._collect_python_imports', 'is_async': False, 'signature': '(skill_dir: Path) -> Set[str]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0020_skillsmanager__collect_python_imports() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._collect_python_imports', 'is_async': False, 'signature': '(skill_dir: Path) -> Set[str]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0020_skillsmanager__collect_python_imports() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._collect_python_imports', 'is_async': False, 'signature': '(skill_dir: Path) -> Set[str]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0020_skillsmanager__collect_python_imports() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._collect_python_imports', 'is_async': False, 'signature': '(skill_dir: Path) -> Set[str]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0021_skillsmanager__is_stdlib_module() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SkillsManager._is_stdlib_module', {'qualname': 'SkillsManager._is_stdlib_module', 'is_async': False, 'signature': '(module_name: str) -> bool', 'occurrence': 1})


def test_behavior_positive_1__0021_skillsmanager__is_stdlib_module() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._is_stdlib_module', 'is_async': False, 'signature': '(module_name: str) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0021_skillsmanager__is_stdlib_module() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._is_stdlib_module', 'is_async': False, 'signature': '(module_name: str) -> bool', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0021_skillsmanager__is_stdlib_module() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._is_stdlib_module', 'is_async': False, 'signature': '(module_name: str) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0021_skillsmanager__is_stdlib_module() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._is_stdlib_module', 'is_async': False, 'signature': '(module_name: str) -> bool', 'occurrence': 1}, variant=2)


def test_function_snapshot__0022_skillsmanager__is_module_available() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SkillsManager._is_module_available', {'qualname': 'SkillsManager._is_module_available', 'is_async': False, 'signature': '(module_name: str) -> bool', 'occurrence': 1})


def test_behavior_positive_1__0022_skillsmanager__is_module_available() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._is_module_available', 'is_async': False, 'signature': '(module_name: str) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0022_skillsmanager__is_module_available() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._is_module_available', 'is_async': False, 'signature': '(module_name: str) -> bool', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0022_skillsmanager__is_module_available() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._is_module_available', 'is_async': False, 'signature': '(module_name: str) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0022_skillsmanager__is_module_available() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._is_module_available', 'is_async': False, 'signature': '(module_name: str) -> bool', 'occurrence': 1}, variant=2)


def test_function_snapshot__0023_skillsmanager__normalize_python_package_name() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SkillsManager._normalize_python_package_name', {'qualname': 'SkillsManager._normalize_python_package_name', 'is_async': False, 'signature': '(module_name: str) -> str', 'occurrence': 1})


def test_behavior_positive_1__0023_skillsmanager__normalize_python_package_name() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._normalize_python_package_name', 'is_async': False, 'signature': '(module_name: str) -> str', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0023_skillsmanager__normalize_python_package_name() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._normalize_python_package_name', 'is_async': False, 'signature': '(module_name: str) -> str', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0023_skillsmanager__normalize_python_package_name() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._normalize_python_package_name', 'is_async': False, 'signature': '(module_name: str) -> str', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0023_skillsmanager__normalize_python_package_name() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._normalize_python_package_name', 'is_async': False, 'signature': '(module_name: str) -> str', 'occurrence': 1}, variant=2)


def test_function_snapshot__0024_skillsmanager__collect_requirements_files() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SkillsManager._collect_requirements_files', {'qualname': 'SkillsManager._collect_requirements_files', 'is_async': False, 'signature': '(skill_dir: Path) -> List[Path]', 'occurrence': 1})


def test_behavior_positive_1__0024_skillsmanager__collect_requirements_files() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._collect_requirements_files', 'is_async': False, 'signature': '(skill_dir: Path) -> List[Path]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0024_skillsmanager__collect_requirements_files() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._collect_requirements_files', 'is_async': False, 'signature': '(skill_dir: Path) -> List[Path]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0024_skillsmanager__collect_requirements_files() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._collect_requirements_files', 'is_async': False, 'signature': '(skill_dir: Path) -> List[Path]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0024_skillsmanager__collect_requirements_files() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._collect_requirements_files', 'is_async': False, 'signature': '(skill_dir: Path) -> List[Path]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0025_skillsmanager__collect_package_json_dirs() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SkillsManager._collect_package_json_dirs', {'qualname': 'SkillsManager._collect_package_json_dirs', 'is_async': False, 'signature': '(skill_dir: Path) -> List[Path]', 'occurrence': 1})


def test_behavior_positive_1__0025_skillsmanager__collect_package_json_dirs() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._collect_package_json_dirs', 'is_async': False, 'signature': '(skill_dir: Path) -> List[Path]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0025_skillsmanager__collect_package_json_dirs() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._collect_package_json_dirs', 'is_async': False, 'signature': '(skill_dir: Path) -> List[Path]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0025_skillsmanager__collect_package_json_dirs() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._collect_package_json_dirs', 'is_async': False, 'signature': '(skill_dir: Path) -> List[Path]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0025_skillsmanager__collect_package_json_dirs() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._collect_package_json_dirs', 'is_async': False, 'signature': '(skill_dir: Path) -> List[Path]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0026_skillsmanager__run_command() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SkillsManager._run_command', {'qualname': 'SkillsManager._run_command', 'is_async': False, 'signature': '(command: List[str], cwd: Optional[Path] = None) -> None', 'occurrence': 1})


def test_behavior_positive_1__0026_skillsmanager__run_command() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._run_command', 'is_async': False, 'signature': '(command: List[str], cwd: Optional[Path] = None) -> None', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0026_skillsmanager__run_command() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._run_command', 'is_async': False, 'signature': '(command: List[str], cwd: Optional[Path] = None) -> None', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0026_skillsmanager__run_command() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._run_command', 'is_async': False, 'signature': '(command: List[str], cwd: Optional[Path] = None) -> None', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0026_skillsmanager__run_command() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._run_command', 'is_async': False, 'signature': '(command: List[str], cwd: Optional[Path] = None) -> None', 'occurrence': 1}, variant=2)


def test_function_snapshot__0027_skillsmanager__install_skill_dependencies() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SkillsManager._install_skill_dependencies', {'qualname': 'SkillsManager._install_skill_dependencies', 'is_async': False, 'signature': '(self, skill_dir: Path) -> Dict[str, Any]', 'occurrence': 1})


def test_behavior_positive_1__0027_skillsmanager__install_skill_dependencies() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._install_skill_dependencies', 'is_async': False, 'signature': '(self, skill_dir: Path) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0027_skillsmanager__install_skill_dependencies() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._install_skill_dependencies', 'is_async': False, 'signature': '(self, skill_dir: Path) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0027_skillsmanager__install_skill_dependencies() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._install_skill_dependencies', 'is_async': False, 'signature': '(self, skill_dir: Path) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0027_skillsmanager__install_skill_dependencies() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._install_skill_dependencies', 'is_async': False, 'signature': '(self, skill_dir: Path) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0028_skillsmanager_upload_skill_archive() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SkillsManager.upload_skill_archive', {'qualname': 'SkillsManager.upload_skill_archive', 'is_async': False, 'signature': '(self, archive_name: str, archive_bytes: bytes) -> Dict[str, Any]', 'occurrence': 1})


def test_behavior_positive_1__0028_skillsmanager_upload_skill_archive() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager.upload_skill_archive', 'is_async': False, 'signature': '(self, archive_name: str, archive_bytes: bytes) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0028_skillsmanager_upload_skill_archive() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager.upload_skill_archive', 'is_async': False, 'signature': '(self, archive_name: str, archive_bytes: bytes) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0028_skillsmanager_upload_skill_archive() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager.upload_skill_archive', 'is_async': False, 'signature': '(self, archive_name: str, archive_bytes: bytes) -> Dict[str, Any]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0028_skillsmanager_upload_skill_archive() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager.upload_skill_archive', 'is_async': False, 'signature': '(self, archive_name: str, archive_bytes: bytes) -> Dict[str, Any]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0029_skillsmanager_skills_path() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SkillsManager.skills_path', {'qualname': 'SkillsManager.skills_path', 'is_async': False, 'signature': '(self) -> Path', 'occurrence': 1})


def test_behavior_positive_1__0029_skillsmanager_skills_path() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager.skills_path', 'is_async': False, 'signature': '(self) -> Path', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0029_skillsmanager_skills_path() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager.skills_path', 'is_async': False, 'signature': '(self) -> Path', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0029_skillsmanager_skills_path() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager.skills_path', 'is_async': False, 'signature': '(self) -> Path', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0029_skillsmanager_skills_path() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager.skills_path', 'is_async': False, 'signature': '(self) -> Path', 'occurrence': 1}, variant=2)


def test_function_snapshot__0030_skillsmanager__load_skills_from_root() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SkillsManager._load_skills_from_root', {'qualname': 'SkillsManager._load_skills_from_root', 'is_async': False, 'signature': '(self, skills_root: Path, skip_names: Optional[set[str]] = None) -> List[SkillTool]', 'occurrence': 1})


def test_behavior_positive_1__0030_skillsmanager__load_skills_from_root() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._load_skills_from_root', 'is_async': False, 'signature': '(self, skills_root: Path, skip_names: Optional[set[str]] = None) -> List[SkillTool]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0030_skillsmanager__load_skills_from_root() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._load_skills_from_root', 'is_async': False, 'signature': '(self, skills_root: Path, skip_names: Optional[set[str]] = None) -> List[SkillTool]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0030_skillsmanager__load_skills_from_root() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._load_skills_from_root', 'is_async': False, 'signature': '(self, skills_root: Path, skip_names: Optional[set[str]] = None) -> List[SkillTool]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0030_skillsmanager__load_skills_from_root() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._load_skills_from_root', 'is_async': False, 'signature': '(self, skills_root: Path, skip_names: Optional[set[str]] = None) -> List[SkillTool]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0031_skillsmanager_load_skills() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SkillsManager.load_skills', {'qualname': 'SkillsManager.load_skills', 'is_async': False, 'signature': '(self) -> List[SkillTool]', 'occurrence': 1})


def test_behavior_positive_1__0031_skillsmanager_load_skills() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager.load_skills', 'is_async': False, 'signature': '(self) -> List[SkillTool]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0031_skillsmanager_load_skills() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager.load_skills', 'is_async': False, 'signature': '(self) -> List[SkillTool]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0031_skillsmanager_load_skills() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager.load_skills', 'is_async': False, 'signature': '(self) -> List[SkillTool]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0031_skillsmanager_load_skills() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager.load_skills', 'is_async': False, 'signature': '(self) -> List[SkillTool]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0032_skillsmanager_get_skills() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SkillsManager.get_skills', {'qualname': 'SkillsManager.get_skills', 'is_async': False, 'signature': '(self, skill_names: List[str] = None) -> List[SkillTool]', 'occurrence': 1})


def test_behavior_positive_1__0032_skillsmanager_get_skills() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager.get_skills', 'is_async': False, 'signature': '(self, skill_names: List[str] = None) -> List[SkillTool]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0032_skillsmanager_get_skills() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager.get_skills', 'is_async': False, 'signature': '(self, skill_names: List[str] = None) -> List[SkillTool]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0032_skillsmanager_get_skills() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager.get_skills', 'is_async': False, 'signature': '(self, skill_names: List[str] = None) -> List[SkillTool]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0032_skillsmanager_get_skills() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager.get_skills', 'is_async': False, 'signature': '(self, skill_names: List[str] = None) -> List[SkillTool]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0033_skillsmanager_get_skills_names() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SkillsManager.get_skills_names', {'qualname': 'SkillsManager.get_skills_names', 'is_async': False, 'signature': '(self) -> List[str]', 'occurrence': 1})


def test_behavior_positive_1__0033_skillsmanager_get_skills_names() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager.get_skills_names', 'is_async': False, 'signature': '(self) -> List[str]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0033_skillsmanager_get_skills_names() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager.get_skills_names', 'is_async': False, 'signature': '(self) -> List[str]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0033_skillsmanager_get_skills_names() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager.get_skills_names', 'is_async': False, 'signature': '(self) -> List[str]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0033_skillsmanager_get_skills_names() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager.get_skills_names', 'is_async': False, 'signature': '(self) -> List[str]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0034_skillsmanager__build_skill_entries() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SkillsManager._build_skill_entries', {'qualname': 'SkillsManager._build_skill_entries', 'is_async': False, 'signature': '(self) -> Dict[str, Dict[str, Any]]', 'occurrence': 1})


def test_behavior_positive_1__0034_skillsmanager__build_skill_entries() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._build_skill_entries', 'is_async': False, 'signature': '(self) -> Dict[str, Dict[str, Any]]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0034_skillsmanager__build_skill_entries() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._build_skill_entries', 'is_async': False, 'signature': '(self) -> Dict[str, Dict[str, Any]]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0034_skillsmanager__build_skill_entries() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._build_skill_entries', 'is_async': False, 'signature': '(self) -> Dict[str, Dict[str, Any]]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0034_skillsmanager__build_skill_entries() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager._build_skill_entries', 'is_async': False, 'signature': '(self) -> Dict[str, Dict[str, Any]]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0035_skillsmanager_get_skills_details() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SkillsManager.get_skills_details', {'qualname': 'SkillsManager.get_skills_details', 'is_async': False, 'signature': '(self) -> Dict[str, Dict[str, Any]]', 'occurrence': 1})


def test_behavior_positive_1__0035_skillsmanager_get_skills_details() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager.get_skills_details', 'is_async': False, 'signature': '(self) -> Dict[str, Dict[str, Any]]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0035_skillsmanager_get_skills_details() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager.get_skills_details', 'is_async': False, 'signature': '(self) -> Dict[str, Dict[str, Any]]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0035_skillsmanager_get_skills_details() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager.get_skills_details', 'is_async': False, 'signature': '(self) -> Dict[str, Dict[str, Any]]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0035_skillsmanager_get_skills_details() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager.get_skills_details', 'is_async': False, 'signature': '(self) -> Dict[str, Dict[str, Any]]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0036_skillsmanager_get_skill_display_names() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SkillsManager.get_skill_display_names', {'qualname': 'SkillsManager.get_skill_display_names', 'is_async': False, 'signature': '(self) -> List[str]', 'occurrence': 1})


def test_behavior_positive_1__0036_skillsmanager_get_skill_display_names() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager.get_skill_display_names', 'is_async': False, 'signature': '(self) -> List[str]', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0036_skillsmanager_get_skill_display_names() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager.get_skill_display_names', 'is_async': False, 'signature': '(self) -> List[str]', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0036_skillsmanager_get_skill_display_names() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager.get_skill_display_names', 'is_async': False, 'signature': '(self) -> List[str]', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0036_skillsmanager_get_skill_display_names() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager.get_skill_display_names', 'is_async': False, 'signature': '(self) -> List[str]', 'occurrence': 1}, variant=2)


def test_function_snapshot__0037_skillsmanager_delete_skill() -> None:
    assert_function_snapshot(SOURCE_FILE, 'SkillsManager.delete_skill', {'qualname': 'SkillsManager.delete_skill', 'is_async': False, 'signature': '(self, skill_dir: str) -> bool', 'occurrence': 1})


def test_behavior_positive_1__0037_skillsmanager_delete_skill() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager.delete_skill', 'is_async': False, 'signature': '(self, skill_dir: str) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_positive_2__0037_skillsmanager_delete_skill() -> None:
    assert_behavior_positive(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager.delete_skill', 'is_async': False, 'signature': '(self, skill_dir: str) -> bool', 'occurrence': 1}, variant=2)


def test_behavior_negative_1__0037_skillsmanager_delete_skill() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager.delete_skill', 'is_async': False, 'signature': '(self, skill_dir: str) -> bool', 'occurrence': 1}, variant=1)


def test_behavior_negative_2__0037_skillsmanager_delete_skill() -> None:
    assert_behavior_negative(MODULE_PATH, SOURCE_FILE, {'qualname': 'SkillsManager.delete_skill', 'is_async': False, 'signature': '(self, skill_dir: str) -> bool', 'occurrence': 1}, variant=2)
