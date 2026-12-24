import asyncio
from pathlib import Path

import pytest

from agent.tools.code_tool import CodeTool

pytestmark = pytest.mark.usefixtures("development_tools")


def test_code_tool_executes_python_code():
    tool = CodeTool(working_directory=str(Path.cwd()))

    result = asyncio.run(
        tool.execute(
            code='print("hello from python tool")',
            working_directory=str(Path.cwd()),
        )
    )

    assert result.success is True
    assert result.content is not None
    assert "hello from python tool" in result.content


def test_code_tool_supports_code_fences_and_args():
    tool = CodeTool(working_directory=str(Path.cwd()))

    result = asyncio.run(
        tool.execute(
            code="""```python
import sys
print("|".join(sys.argv[1:]))
```""",
            args=["alpha", "beta"],
            working_directory=str(Path.cwd()),
        )
    )

    assert result.success is True
    assert result.content is not None
    assert "alpha|beta" in result.content


def test_code_tool_returns_python_error():
    tool = CodeTool(working_directory=str(Path.cwd()))

    result = asyncio.run(
        tool.execute(
            code='raise ValueError("boom")',
            working_directory=str(Path.cwd()),
        )
    )

    assert result.success is False
    assert result.error is not None
    assert "exit code" in result.error.lower()
    assert "ValueError: boom" in result.error


def test_code_tool_prefers_utf8_when_locale_is_gbk(monkeypatch):
    monkeypatch.setattr("agent.tools.code_tool.locale.getpreferredencoding", lambda _do_setlocale=False: "gbk")

    stdout_text, stderr_text = CodeTool._decode_output("北京当前天气信息".encode("utf-8"), "穿衣建议".encode("utf-8"))

    assert stdout_text == "北京当前天气信息"
    assert stderr_text == "穿衣建议"
