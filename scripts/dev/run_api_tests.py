"""Run the maintained API regression suite in an isolated test workspace."""

import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory


PROJECT_ROOT = Path(__file__).resolve().parents[2]
API_BEHAVIOR_TESTS = (
    "test_chat_request_reasoning.py",
    "test_collaboration.py",
    "test_conversation_projects.py",
    "test_history_summary.py",
    "test_kb_progress.py",
    "test_kb_regex.py",
    "test_kb_tuning.py",
    "test_live_queue_runtime.py",
    "test_multimodal_chat_images.py",
    "test_personalization.py",
    "test_runtime_usage.py",
    "test_vm_routing.py",
)
PYTHON_ENVIRONMENT = {
    "PATH", "SYSTEMROOT", "SYSTEMDRIVE", "WINDIR", "COMSPEC", "PATHEXT", "APPDATA", "LOCALAPPDATA",
    "HOME", "USERPROFILE", "TEMP", "TMP", "TMPDIR", "LANG", "LC_ALL", "PYTHONPATH",
}


def api_tests() -> list[str]:
    directory = PROJECT_ROOT / "test"
    paths = {
        *directory.glob("test_api_*.py"),
        *directory.glob("test_*_api.py"),
        *(directory / name for name in API_BEHAVIOR_TESTS),
    }
    return [str(path.relative_to(PROJECT_ROOT)) for path in sorted(paths)]


def test_environment(runtime: Path) -> dict[str, str]:
    config = runtime / "config.json"
    config.write_text(json.dumps({
        "log": {"log_level": "WARNING"},
        "database": {"type": "sqlite"},
    }), encoding="utf-8")
    shutil.copytree(PROJECT_ROOT / "resource" / "agents", runtime / "resource" / "agents")
    env = {key: value for key, value in os.environ.items() if key.upper() in PYTHON_ENVIRONMENT}
    env.update({
        "RUNTIME_ROOT": str(runtime),
        "CONFIG_FILE": str(config),
        "TASI_DISABLE_DOTENV": "1",
        "PADDLE_PDX_DISABLE_MODEL_SOURCE_CHECK": "True",
        "PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1",
    })
    return env


def main(arguments: list[str]) -> int:
    if any(arg in ("-h", "--help") for arg in arguments):
        print(
            "Usage: python scripts/dev/run_api_tests.py [--coverage] [PYTEST_OPTIONS]\n"
            "Run the API behavior and HTTP regression tests with a temporary local configuration.\n"
            "--coverage reports line and branch coverage for src/api and src/routers.\n"
            "Options are passed to pytest. Example: -k settings -x --junitxml=api-results.xml\n"
            "With dependencies managed by uv:\n"
            "  uv run --group api --group dev python scripts/dev/run_api_tests.py\n"
            "  uv run --group api --group dev --with coverage python scripts/dev/run_api_tests.py --coverage"
        )
        return 0
    if importlib.util.find_spec("pytest") is None:
        print(
            "pytest is missing. Run: uv run --group api --group dev python scripts/dev/run_api_tests.py",
            file=sys.stderr,
        )
        return 2
    measure = "--coverage" in arguments
    if measure and importlib.util.find_spec("coverage") is None:
        print("coverage is missing. Add --with coverage to the uv run command.", file=sys.stderr)
        return 2
    pytest_args = [arg for arg in arguments if arg != "--coverage"]
    with TemporaryDirectory(prefix="tasi-api-tests-") as directory:
        workspace = Path(directory)
        env = test_environment(workspace)
        command = [sys.executable, "-m"]
        if measure:
            env["COVERAGE_FILE"] = str(workspace / ".coverage")
            command += ["coverage", "run", "--branch", "--source=src/api,src/routers", "-m"]
        status = subprocess.run(
            [*command, "pytest", "-q", *api_tests(), *pytest_args], cwd=PROJECT_ROOT, env=env,
        ).returncode
        if not measure or status:
            return status
        report = workspace / "coverage.json"
        subprocess.run(
            [sys.executable, "-m", "coverage", "json", "--quiet", "-o", str(report)],
            cwd=PROJECT_ROOT, env=env, check=True,
        )
        totals = json.loads(report.read_text(encoding="utf-8"))["totals"]
        for label, covered_key, total_key in (
            ("Lines", "covered_lines", "num_statements"),
            ("Branches", "covered_branches", "num_branches"),
        ):
            covered, total = totals[covered_key], totals[total_key]
            print(f"{label} covered: {covered}/{total} ({covered / total:.2%})", flush=True)
        return subprocess.run(
            [sys.executable, "-m", "coverage", "report", "--show-missing"], cwd=PROJECT_ROOT, env=env,
        ).returncode


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
