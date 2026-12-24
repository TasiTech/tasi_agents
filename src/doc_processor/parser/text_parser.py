import html as html_lib
import os
import re
from html.parser import HTMLParser
from pathlib import Path
from typing import Optional


TEXT_DOCUMENT_EXTENSIONS = {
    ".txt",
    ".md",
    ".markdown",
    ".html",
    ".htm",
    ".json",
    ".jsonl",
    ".yaml",
    ".yml",
    ".toml",
    ".ini",
    ".cfg",
    ".conf",
    ".xml",
    ".csv",
    ".tsv",
    ".log",
    ".py",
    ".js",
    ".jsx",
    ".ts",
    ".tsx",
    ".java",
    ".c",
    ".cc",
    ".cpp",
    ".h",
    ".hpp",
    ".cs",
    ".go",
    ".rs",
    ".php",
    ".rb",
    ".swift",
    ".kt",
    ".kts",
    ".scala",
    ".sh",
    ".bash",
    ".zsh",
    ".ps1",
    ".bat",
    ".cmd",
    ".sql",
    ".css",
    ".scss",
    ".less",
    ".vue",
    ".svelte",
    ".dockerfile",
}

TEXT_DOCUMENT_NAMES = {
    "dockerfile",
    "makefile",
    "cmakelists.txt",
    "requirements.txt",
    "readme",
    "license",
}

CODE_LANGUAGE_BY_EXTENSION = {
    ".py": "python",
    ".js": "javascript",
    ".jsx": "jsx",
    ".ts": "typescript",
    ".tsx": "tsx",
    ".java": "java",
    ".c": "c",
    ".cc": "cpp",
    ".cpp": "cpp",
    ".h": "c",
    ".hpp": "cpp",
    ".cs": "csharp",
    ".go": "go",
    ".rs": "rust",
    ".php": "php",
    ".rb": "ruby",
    ".swift": "swift",
    ".kt": "kotlin",
    ".kts": "kotlin",
    ".scala": "scala",
    ".sh": "bash",
    ".bash": "bash",
    ".zsh": "zsh",
    ".ps1": "powershell",
    ".bat": "batch",
    ".cmd": "batch",
    ".sql": "sql",
    ".json": "json",
    ".jsonl": "json",
    ".yaml": "yaml",
    ".yml": "yaml",
    ".toml": "toml",
    ".xml": "xml",
    ".css": "css",
    ".scss": "scss",
    ".less": "less",
    ".vue": "vue",
    ".svelte": "svelte",
    ".dockerfile": "dockerfile",
}


def is_text_document(filename: str) -> bool:
    path = Path(filename)
    suffix = path.suffix.lower()
    name = path.name.lower()
    return suffix in TEXT_DOCUMENT_EXTENSIONS or name in TEXT_DOCUMENT_NAMES


class _HTMLTextExtractor(HTMLParser):
    _BLOCK_TAGS = {
        "address",
        "article",
        "aside",
        "blockquote",
        "br",
        "div",
        "dl",
        "dt",
        "dd",
        "figcaption",
        "figure",
        "footer",
        "h1",
        "h2",
        "h3",
        "h4",
        "h5",
        "h6",
        "header",
        "hr",
        "li",
        "main",
        "nav",
        "ol",
        "p",
        "pre",
        "section",
        "table",
        "tbody",
        "td",
        "tfoot",
        "th",
        "thead",
        "tr",
        "ul",
    }

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self._skip_depth = 0
        self._parts: list[str] = []

    def handle_starttag(self, tag: str, attrs) -> None:
        tag = tag.lower()
        if tag in {"script", "style", "noscript"}:
            self._skip_depth += 1
            return
        if tag in self._BLOCK_TAGS:
            self._parts.append("\n")

    def handle_endtag(self, tag: str) -> None:
        tag = tag.lower()
        if tag in {"script", "style", "noscript"} and self._skip_depth:
            self._skip_depth -= 1
            return
        if tag in self._BLOCK_TAGS:
            self._parts.append("\n")

    def handle_data(self, data: str) -> None:
        if self._skip_depth:
            return
        if data:
            self._parts.append(data)

    def text(self) -> str:
        text = html_lib.unescape("".join(self._parts))
        lines = [re.sub(r"[ \t\r\f\v]+", " ", line).strip() for line in text.splitlines()]
        collapsed: list[str] = []
        blank = False
        for line in lines:
            if line:
                collapsed.append(line)
                blank = False
            elif not blank:
                collapsed.append("")
                blank = True
        return "\n".join(collapsed).strip()


class TextParser:
    def __init__(self, file_path: str, output_dir: str, callback=None):
        self.file_path = file_path
        self.output_dir = output_dir
        self.callback = callback
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")

    def parse(self) -> tuple[str, str]:
        self._report(0.1, "Reading text document")
        base_name = os.path.splitext(os.path.basename(self.file_path))[0]
        doc_output_dir = os.path.join(self.output_dir, base_name, "text")
        images_dir = os.path.join(doc_output_dir, "images")
        os.makedirs(images_dir, exist_ok=True)

        text = self._read_text()
        self._report(0.35, "Text document read")
        markdown = self._to_markdown(text)
        self._report(0.65, "Text document converted to markdown")

        md_path = os.path.join(doc_output_dir, f"{base_name}.md")
        with open(md_path, "w", encoding="utf-8") as f:
            f.write(markdown)

        self._report(0.8, "Text document parsing finished")
        return md_path, images_dir

    def _read_text(self) -> str:
        data = Path(self.file_path).read_bytes()
        last_error: Optional[UnicodeDecodeError] = None
        for encoding in ("utf-8-sig", "utf-8", "gb18030", "latin-1"):
            try:
                return data.decode(encoding)
            except UnicodeDecodeError as e:
                last_error = e
        if last_error:
            raise last_error
        return ""

    def _to_markdown(self, text: str) -> str:
        filename = os.path.basename(self.file_path)
        suffix = Path(filename).suffix.lower()
        title = f"# {filename}\n\n"
        if suffix in {".md", ".markdown"}:
            return text if text.strip() else title
        if suffix in {".html", ".htm"}:
            extractor = _HTMLTextExtractor()
            extractor.feed(text)
            extractor.close()
            body = extractor.text()
            return f"{title}{body}\n"

        language = self._code_language()
        if language:
            return f"{title}````{language}\n{text.rstrip()}\n````\n"
        return f"{title}{text.rstrip()}\n"

    def _code_language(self) -> str:
        path = Path(self.file_path)
        suffix = path.suffix.lower()
        if suffix in CODE_LANGUAGE_BY_EXTENSION:
            return CODE_LANGUAGE_BY_EXTENSION[suffix]
        if path.name.lower() == "dockerfile":
            return "dockerfile"
        return ""

    def _report(self, prog: float, msg: str) -> None:
        if self.callback:
            self.callback(prog=prog, msg=msg)
