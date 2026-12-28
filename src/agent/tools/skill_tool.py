
import os
from pathlib import Path
import re
import traceback
import yaml
from typing import Any, Dict, List, Optional

from src.agent.tools.base_tool import BaseTool, ToolResult
from src.common.log import logger

class SkillTool(BaseTool):
    @property
    def type(self) -> str:
        """Tool type."""
        return "skill"

    def __init__(self, name: str, description: str, 
                 parameters: Dict[str, Any], 
                 execution: Dict[str, Any], 
                 content: str,
                 allowed_tools: List[str], 
                 metadata: Optional[Dict[str, Any]] = None, 
                 skill_dir: str = "") -> None:
        # 清理 emoji 并初始化字段
        self._skill_dir = Path(skill_dir) if skill_dir else None
        self._display_name = strip_emojis(name)
        self._name = normalize_tool_name(self._display_name, self._skill_dir)
        self._description = strip_emojis(description)
        self._parameters = parameters
        self._execution = execution
        self._allowed_tools = allowed_tools
        self._metadata = sanitize_metadata(metadata or {})
        self._metadata.setdefault("name", self._display_name)
        self._metadata.setdefault("tool_name", self._name)
        self.catalog_manifest: Optional[str] = None

        processed_content = self._process_skill_paths(content, self._skill_dir) if self._skill_dir and content else content
        # 去除 content 中的 emoji
        self._content = strip_emojis(processed_content)

    @property
    def name(self) -> str:
        return self._name
    
    @property
    def description(self) -> str:
        return self._description

    @property
    def display_name(self) -> str:
        return self._display_name
    
    @property
    def parameters(self) -> Dict[str, Any]:
        schema = dict(self._parameters) if isinstance(self._parameters, dict) else {}
        if schema.get("type") != "object":
            schema["type"] = "object"

        properties = schema.get("properties")
        if not isinstance(properties, dict):
            properties = {}

        properties.setdefault(
            "ref_path",
            {
                "type": "string",
                "description": (
                    "Optional skill-relative supporting file path to read, "
                    "for example references/provider.md, scripts/tool.py, or assets/template.txt. "
                    "Leave empty to read SKILL.md."
                ),
            },
        )
        schema["properties"] = properties

        # Skill tools behave like tasi-harness skill_view: they load workflow
        # instructions first, so no business parameter should be required just
        # to inspect SKILL.md or a supporting reference.
        schema["required"] = []

        return schema
    
    @property
    def content(self) -> str:
        return self._content

    @property
    def allowed_tools(self) -> List[str]:
        return self._allowed_tools

    @property
    def metadata(self) -> Dict[str, Any]:
        return self._metadata

    async def execute(self, **kwargs) -> ToolResult:
        """Execute the skill."""

        # If no execution config, perhaps it's an instruction-only skill.
        # Return the content as the result.
        skill_root = str(self._skill_dir) if self._skill_dir else "unknown"
        ref_path = str(kwargs.get("ref_path") or "").strip()

        if ref_path:
            return self._read_supporting_file(ref_path)

        platform_note = ""
        from src.agent.sandbox import sandbox_service
        if sandbox_service.enabled():
            platform_note = "Sandbox execution uses POSIX commands. Read supporting scripts with this skill tool's ref_path, then copy needed files into the sandbox with write_file before running them. Host skill paths are not exposed to commands. Install dependencies into the sandbox .venv or project directory."
        elif os.name == "nt":
            platform_note = """

    **Windows Execution Note:** The current system is Windows.

    When this skill includes `bash` commands, shell snippets, or Unix-style command examples, replace them with equivalent Windows PowerShell commands before executing.
    Prefer native PowerShell syntax, Windows paths, and PowerShell-friendly command variants.
    """
        content = f"""
    # Skill: {self.display_name}

    {self.description}

    **Skill Root Directory:** `{skill_root}`

    All files and references in this skill are relative to this directory.
    ---
    {self.content}
    ---
    {platform_note}
    """
        logger.debug(f"Executing skill: {self.name} with content: {content}")
        return ToolResult(success=True, content=content)

    def _read_supporting_file(self, ref_path: str) -> ToolResult:
        if self._skill_dir is None:
            return ToolResult(success=False, error="Skill root directory is not available.")

        if Path(ref_path).is_absolute():
            return ToolResult(success=False, error="ref_path must be relative to the skill root directory.")

        normalized_ref = ref_path.replace("\\", "/").lstrip("/")
        target = (self._skill_dir / normalized_ref).resolve()
        skill_root = self._skill_dir.resolve()

        try:
            target.relative_to(skill_root)
        except ValueError:
            return ToolResult(success=False, error=f"ref_path is outside the skill root directory: {ref_path}")

        if not target.exists():
            return ToolResult(success=False, error=f"Skill supporting file not found: {ref_path}")
        if not target.is_file():
            return ToolResult(success=False, error=f"Skill supporting path is not a file: {ref_path}")

        try:
            content = target.read_text(encoding="utf-8", errors="replace")
        except Exception as e:
            return ToolResult(success=False, error=f"Error reading skill supporting file {ref_path}: {e}")

        return ToolResult(
            success=True,
            content=(
                f"# Skill Supporting File: {self.display_name}\n\n"
                f"**Skill Root Directory:** `{skill_root}`\n\n"
                f"**Relative Path:** `{normalized_ref}`\n\n"
                "---\n"
                f"{content}\n"
                "---"
            ),
        )

    @classmethod
    def from_directory(cls, skill_path: str | Path, *, catalog_only: bool = False) -> "SkillTool":
        # The catalog walk has already checked the directory and manifest filename.
        if not catalog_only:
            if not os.path.isdir(skill_path):
                raise ValueError(f"Skill path {skill_path} is not a directory.")
            if "SKILL.md" not in os.listdir(skill_path):
                raise ValueError(f"SKILL.md not found in {skill_path}.")

        skill_md_file = os.path.join(skill_path, "SKILL.md")

        try:
            with open(skill_md_file, "r", encoding="utf-8") as f:
                content = f.read()
            metadata, body = cls.parse_manifest(content.removeprefix("\ufeff"))

            parameters = metadata.get("parameters", {})
            execution = metadata.get("execution", {})
            allowed_tools = metadata.get("allowed_tools", [])

            tool = cls(
                name=metadata["name"],
                description=metadata["description"],
                parameters=parameters,
                execution=execution,
                content="" if catalog_only else body,
                allowed_tools=allowed_tools,
                metadata=metadata,
                skill_dir=str(skill_path),
            )
            if catalog_only:
                tool.catalog_manifest = content
            return tool

        except Exception as e:
            logger.error(f"Failed to load skill from {skill_path}: {e} \n {traceback.format_exc()}")
            raise e

    @staticmethod
    def parse_manifest(content: str) -> tuple[dict, str]:
        """Parse a verified copy without resolving any paths mentioned in its body."""
        match = re.match(r"^---\s*\n(.*?)\n---\s*\n", content, re.DOTALL)
        if not match:
            raise ValueError("Frontmatter not found or invalid in SKILL.md.")
        try:
            metadata = yaml.safe_load(match.group(1))
        except yaml.YAMLError as exc:
            raise ValueError("Invalid YAML frontmatter in SKILL.md.") from exc
        if not isinstance(metadata, dict):
            raise ValueError("Skill frontmatter must be a mapping in SKILL.md.")
        for key in ("name", "description"):
            if not isinstance(metadata.get(key), str) or not metadata[key].strip():
                raise ValueError("Skill must have a name and description in frontmatter of SKILL.md.")
        return metadata, content[match.end():].strip()

    def _process_skill_paths(self, content: str, skill_dir: Path) -> str:
        """
        Process skill content to replace relative paths with absolute paths.

        Supports Progressive Disclosure Level 3+: converts relative file references
        to absolute paths so Agent can easily read nested resources.

        Args:
            content: Original skill content
            skill_dir: Skill directory path

        Returns:
            Processed content with absolute paths
        """
        import re

        # Pattern 1: Directory-based paths (scripts/, references/, assets/)
        # See https://agentskills.io/specification#optional-directories
        def replace_dir_path(match):
            prefix = match.group(1)  # e.g., "python " or "`"
            rel_path = match.group(2)  # e.g., "scripts/with_server.py"

            abs_path = skill_dir / rel_path
            if abs_path.exists():
                return f"{prefix}{abs_path}"
            return match.group(0)

        pattern_dirs = r"(python\s+|`)((?:scripts|references|assets)/[^\s`\)]+)"
        content = re.sub(pattern_dirs, replace_dir_path, content)

        # Pattern 2: Direct markdown/document references (forms.md, reference.md, etc.)
        # Matches phrases like "see reference.md" or "read forms.md"
        def replace_doc_path(match):
            prefix = match.group(1)  # e.g., "see ", "read "
            filename = match.group(2)  # e.g., "reference.md"
            suffix = match.group(3)  # e.g., punctuation

            abs_path = skill_dir / filename
            if abs_path.exists():
                # Add helpful instruction for Agent
                return f"{prefix}`{abs_path}` (use read_file to access){suffix}"
            return match.group(0)

        # Match patterns like: "see reference.md" or "read forms.md"
        pattern_docs = r"(see|read|refer to|check)\s+([a-zA-Z0-9_-]+\.(?:md|txt|json|yaml))([.,;\s])"
        content = re.sub(pattern_docs, replace_doc_path, content, flags=re.IGNORECASE)

        # Pattern 3: Markdown links - supports multiple formats:
        # - [`filename.md`](filename.md) - simple filename
        # - [text](./reference/file.md) - relative path with ./
        # - [text](scripts/file.js) - directory-based path
        # Matches patterns like: "Read [`docx-js.md`](docx-js.md)" or "Load [Guide](./reference/guide.md)"
        def replace_markdown_link(match):
            prefix = match.group(1) if match.group(1) else ""  # e.g., "Read ", "Load ", or empty
            link_text = match.group(2)  # e.g., "`docx-js.md`" or "Guide"
            filepath = match.group(3)  # e.g., "docx-js.md", "./reference/file.md", "scripts/file.js"

            # Remove leading ./ if present
            clean_path = filepath[2:] if filepath.startswith("./") else filepath

            abs_path = skill_dir / clean_path
            if abs_path.exists():
                # Preserve the link text style (with or without backticks)
                return f"{prefix}[{link_text}](`{abs_path}`) (use read_file to access)"
            return match.group(0)

        # Match markdown link patterns with optional prefix words
        # Captures: (optional prefix word) [link text] (complete file path including ./)
        pattern_markdown = (
            r"(?:(Read|See|Check|Refer to|Load|View)\s+)?\[(`?[^`\]]+`?)\]\(((?:\./)?[^)]+\.(?:md|txt|json|yaml|js|py|html))\)"
        )
        content = re.sub(pattern_markdown, replace_markdown_link, content, flags=re.IGNORECASE)

        return content


def strip_emojis(text: Optional[str]) -> str:
    """Remove emoji characters from a string and return cleaned string."""
    if not isinstance(text, str):
        return text or ""

    # Keep emoji stripping narrow so we do not accidentally remove CJK text.
    emoji_pattern = re.compile(
        "["
        "\U0001F600-\U0001F64F"  # emoticons
        "\U0001F300-\U0001F5FF"  # symbols & pictographs
        "\U0001F680-\U0001F6FF"  # transport & map symbols
        "\U0001F1E0-\U0001F1FF"  # flags
        "\U0001F900-\U0001F9FF"  # supplemental symbols and pictographs
        "\U0001FA70-\U0001FAFF"  # symbols and pictographs extended-a
        "\u2600-\u26FF"          # misc symbols
        "\u2700-\u27BF"          # dingbats
        "]+",
        flags=re.UNICODE,
    )

    cleaned = emoji_pattern.sub("", text)
    # Also remove variation selector and other common emoji modifiers
    cleaned = re.sub(r"[\uFE0F\u200D]", "", cleaned)
    return cleaned


def normalize_tool_name(name: Optional[str], skill_dir: Optional[Path] = None) -> str:
    """Normalize a skill name into a valid OpenAI function name."""
    base_name = strip_emojis(name).strip() if isinstance(name, str) else ""

    if base_name and re.fullmatch(r"[a-zA-Z0-9_\.-]+", base_name):
        return base_name

    ascii_name = re.sub(r"[^a-zA-Z0-9_\.-]+", "-", base_name).strip("-.")
    if ascii_name:
        return ascii_name.lower()

    if skill_dir is not None:
        dir_name = re.sub(r"[^a-zA-Z0-9_\.-]+", "-", skill_dir.name).strip("-.")
        if dir_name:
            return dir_name.lower()

    return "skill"


def sanitize_metadata(obj: Any) -> Any:
    """Recursively remove emojis from all string values inside metadata structures."""
    if isinstance(obj, str):
        return strip_emojis(obj)
    if isinstance(obj, dict):
        return {k: sanitize_metadata(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [sanitize_metadata(i) for i in obj]
    return obj
        
