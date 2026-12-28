"""Copy a closed set of installed Python distributions into an offline worker stage."""
import argparse
import shutil
import sysconfig
from importlib.metadata import distribution
from pathlib import Path

packages = """requests pydantic PyYAML jieba boto3 botocore cryptography defusedxml fastapi
              lxml markdown2 mcp numpy openpyxl pandas Pillow pypdf python-docx python-pptx
              redis regex reportlab tabulate packaging pip""".split()

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--requirements", action="store_true")
parser.add_argument("--target", type=Path, default=Path("/worker-deps"))
args = parser.parse_args()
if args.requirements:
    print("\n".join(packages))
    raise SystemExit(0)

from packaging.requirements import Requirement
from packaging.utils import canonicalize_name

root = Path(sysconfig.get_path("purelib")).resolve()
target = args.target
seen = set()
while packages:
    name = canonicalize_name(packages.pop())
    if name in seen:
        continue
    seen.add(name)
    dist = distribution(name)
    for spec in dist.requires or ():
        dep = Requirement(spec)
        if dep.marker is None or dep.marker.evaluate({"extra": ""}):
            packages.append(dep.name)
    files = set(dist.files or ())
    # Offline API builds may include backported python-pptx modules absent
    # from the original wheel's RECORD. Include the package's source only.
    if name == "python-pptx":
        files.update(p.relative_to(root) for p in (root / "pptx").rglob("*.py"))
    for item in files:
        if (".." in item.parts or item.is_absolute() or "__pycache__" in item.parts
                or item.name in {"direct_url.json", "REQUESTED"} or item.suffix == ".pyc"):
            continue
        path = Path(dist.locate_file(item))
        if path.is_symlink() or not path.resolve().is_relative_to(root):
            raise ValueError(f"Invalid distribution file for {name}")
        dest = target / path.relative_to(root)
        dest.parent.mkdir(exist_ok=True, parents=True)
        shutil.copyfile(path, dest)
        dest.chmod(0o755 if path.stat().st_mode & 0o111 else 0o644)
print("Copied runtime distributions:", len(seen))
