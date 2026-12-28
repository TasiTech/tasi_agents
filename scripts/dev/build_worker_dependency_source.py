"""Reuse the developer's installed worker packages on compatible Linux hosts."""

import os
from pathlib import Path
import subprocess
import sys
import tempfile


def main():
    image, base = sys.argv[1:]
    libc = os.confstr("CS_GNU_LIBC_VERSION") or ""
    if (sys.version_info[:2] != (3, 12) or not libc.startswith("glibc ")
            or tuple(map(int, libc.split()[1].split("."))) > (2, 36)):
        return 1
    root = Path(__file__).resolve().parents[2]
    with tempfile.TemporaryDirectory(prefix="tasi-dev-worker-deps-") as directory:
        stage = Path(directory)
        subprocess.run([sys.executable, "-I", "-B", str(root / "docker/worker_deps.py"),
                        "--target", str(stage / "packages")], check=True)
        (stage / "Dockerfile").write_text(
            "ARG BASE\nFROM ${BASE}\nCOPY packages/ /usr/local/lib/python3.12/site-packages/\n",
            encoding="ascii",
        )
        subprocess.run(["docker", "build", "--pull=false", "--network", "none",
                        "--build-arg", "BASE=" + base, "-t", image, str(stage)], check=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
