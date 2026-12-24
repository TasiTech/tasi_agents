#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import os
import shlex
import shutil
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path


def _run(cmd: list[str], *, cwd: Path, env: dict[str, str] | None = None) -> int:
    process = subprocess.run(cmd, cwd=cwd, env=env)
    return int(process.returncode)


def _resolve_npm_executable() -> str | None:
    candidates = ["npm.cmd", "npm"] if os.name == "nt" else ["npm"]
    for candidate in candidates:
        if shutil.which(candidate):
            return candidate
    return None


def _format_cmd(cmd: list[str]) -> str:
    return " ".join(shlex.quote(part) for part in cmd)


def _resolved_result_path(project_root: Path, raw_path: str) -> Path:
    target = Path(raw_path)
    if not target.is_absolute():
        target = project_root / target
    return target


def _build_pytest_env(project_root: Path) -> dict[str, str]:
    env = dict(os.environ)
    # Avoid loading system/global pytest plugins (e.g. ROS launch_testing in WSL),
    # which can break collection for this repository.
    env["PYTEST_DISABLE_PLUGIN_AUTOLOAD"] = "1"

    src_path = str(project_root / "src")
    root_path = str(project_root)
    existing_pythonpath = env.get("PYTHONPATH", "")
    path_parts = [src_path, root_path]
    if existing_pythonpath:
        path_parts.append(existing_pythonpath)
    env["PYTHONPATH"] = os.pathsep.join(path_parts)
    return env


def _write_result_file(
    *,
    result_path: Path,
    started_at: datetime,
    ended_at: datetime,
    overall_exit_code: int,
    steps: list[dict[str, object]],
) -> None:
    result_path.parent.mkdir(parents=True, exist_ok=True)
    report = {
        "started_at": started_at.isoformat(),
        "ended_at": ended_at.isoformat(),
        "duration_seconds": round((ended_at - started_at).total_seconds(), 3),
        "overall_exit_code": int(overall_exit_code),
        "overall_status": "passed" if overall_exit_code == 0 else "failed",
        "steps": steps,
    }
    result_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Regenerate and run generated unit tests.")
    parser.add_argument("--regen", action="store_true", help="Regenerate generated unit tests before running")
    parser.add_argument("--clean", action="store_true", help="Clean generated tests when regenerating")
    parser.add_argument("--skip-python", action="store_true", help="Skip Python unit tests")
    parser.add_argument("--skip-ts", action="store_true", help="Skip TypeScript unit tests")
    parser.add_argument("--pytest-args", default="-q", help="Extra pytest args, e.g. '-q -x'")
    parser.add_argument("--vitest-args", default="", help="Extra vitest args, e.g. '--reporter=dot'")
    parser.add_argument(
        "--result-file",
        default=".tmp/generated_unit_tests_result.json",
        help="Path to write structured test result report (JSON)",
    )
    args = parser.parse_args()

    project_root = Path(__file__).resolve().parents[1]
    python_exe = sys.executable
    result_file = _resolved_result_path(project_root, args.result_file)
    started_at = datetime.now(timezone.utc)
    steps: list[dict[str, object]] = []
    overall_exit_code = 0

    def record_skipped(name: str, reason: str) -> None:
        steps.append(
            {
                "name": name,
                "status": "skipped",
                "reason": reason,
            }
        )

    def run_step(
        *,
        name: str,
        cmd: list[str],
        env: dict[str, str] | None = None,
    ) -> int:
        step_started = time.perf_counter()
        code = _run(cmd, cwd=project_root, env=env)
        steps.append(
            {
                "name": name,
                "status": "passed" if code == 0 else "failed",
                "exit_code": code,
                "duration_seconds": round(time.perf_counter() - step_started, 3),
                "command": _format_cmd(cmd),
            }
        )
        return code

    if args.regen:
        if not args.skip_python:
            cmd = [python_exe, str(project_root / "tools" / "generated_tests" / "generate_unit_tests.py")]
            if args.clean:
                cmd.append("--clean")
            code = run_step(name="regen_python_tests", cmd=cmd)
            if code != 0:
                overall_exit_code = code
                ended_at = datetime.now(timezone.utc)
                _write_result_file(
                    result_path=result_file,
                    started_at=started_at,
                    ended_at=ended_at,
                    overall_exit_code=overall_exit_code,
                    steps=steps,
                )
                return overall_exit_code
        else:
            record_skipped("regen_python_tests", "disabled by --skip-python")

        if not args.skip_ts:
            cmd = [python_exe, str(project_root / "tools" / "generated_tests" / "generate_ts_unit_tests.py")]
            if args.clean:
                cmd.append("--clean")
            code = run_step(name="regen_ts_tests", cmd=cmd)
            if code != 0:
                overall_exit_code = code
                ended_at = datetime.now(timezone.utc)
                _write_result_file(
                    result_path=result_file,
                    started_at=started_at,
                    ended_at=ended_at,
                    overall_exit_code=overall_exit_code,
                    steps=steps,
                )
                return overall_exit_code
        else:
            record_skipped("regen_ts_tests", "disabled by --skip-ts")
    else:
        record_skipped("regen_python_tests", "disabled by default (use --regen)")
        record_skipped("regen_ts_tests", "disabled by default (use --regen)")

    if not args.skip_python:
        pytest_cmd = [python_exe, "-m", "pytest", "test/unit_generated", *shlex.split(args.pytest_args)]
        code = run_step(
            name="run_python_generated_tests",
            cmd=pytest_cmd,
            env=_build_pytest_env(project_root),
        )
        if code != 0:
            overall_exit_code = code
            ended_at = datetime.now(timezone.utc)
            _write_result_file(
                result_path=result_file,
                started_at=started_at,
                ended_at=ended_at,
                overall_exit_code=overall_exit_code,
                steps=steps,
            )
            return overall_exit_code
    else:
        record_skipped("run_python_generated_tests", "disabled by --skip-python")

    if not args.skip_ts:
        ts_env = {**os.environ, "PROJECT_ROOT": str(project_root)}
        npm_executable = _resolve_npm_executable()
        if not npm_executable:
            print("Skip TypeScript tests: npm executable not found in PATH")
            record_skipped("run_ts_generated_tests", "npm executable not found in PATH")
            ended_at = datetime.now(timezone.utc)
            _write_result_file(
                result_path=result_file,
                started_at=started_at,
                ended_at=ended_at,
                overall_exit_code=overall_exit_code,
                steps=steps,
            )
            return overall_exit_code
        vitest_cmd = [
            npm_executable,
            "--prefix",
            str(project_root / "src" / "webui"),
            "run",
            "test:generated",
            "--",
            *shlex.split(args.vitest_args),
        ]
        code = run_step(name="run_ts_generated_tests", cmd=vitest_cmd, env=ts_env)
        if code != 0:
            overall_exit_code = code
            ended_at = datetime.now(timezone.utc)
            _write_result_file(
                result_path=result_file,
                started_at=started_at,
                ended_at=ended_at,
                overall_exit_code=overall_exit_code,
                steps=steps,
            )
            return overall_exit_code
    else:
        record_skipped("run_ts_generated_tests", "disabled by --skip-ts")

    ended_at = datetime.now(timezone.utc)
    _write_result_file(
        result_path=result_file,
        started_at=started_at,
        ended_at=ended_at,
        overall_exit_code=overall_exit_code,
        steps=steps,
    )
    print(f"Test result written to: {result_file}")
    return overall_exit_code


if __name__ == "__main__":
    raise SystemExit(main())
