"""Offline import smoke test for the VM image. No Docker daemon or network."""
import ast
import csv
from importlib import metadata
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import sysconfig
import tomllib

from packaging.requirements import Requirement
from packaging.utils import canonicalize_name


ROOT = Path(__file__).resolve().parents[1]
DOCKERFILE = (ROOT / "docker/Dockerfile.vm-worker").read_text(encoding="utf-8")


def _stage(target: Path):
    # Interpret only COPY and the declarative VM module allowlist. Never run
    # Dockerfile instructions under the developer's interpreter.
    stage = DOCKERFILE.split(" AS staging\n", 1)[1].split("\nFROM ", 1)[0]
    modules = ast.literal_eval(re.search(r"p\.stem not in (\{[^}]+\})", stage)[1])
    assert {"packages", "worker", "wire", "transfer", "bridge", "tool_catalog", "workspace_tools",
            "mcp_demo", "mcp_demo_server", "mcp_runtime"} <= modules
    assert not modules.intersection({"server", "hypervisor", "node", "client", "guest"})
    for instruction in re.findall(r"^COPY (.+)$", stage, re.MULTILINE):
        *files, dest = instruction.split()
        assert dest.startswith("src/") and ".." not in dest
        for source in files:
            assert source.startswith("src/") and ".." not in source
            path = ROOT / source
            for item in path.rglob("*.py") if path.is_dir() else [path]:
                if item.parent == ROOT / "src/agent/vm" and item.stem not in modules:
                    continue
                location = target / dest / (item.relative_to(path) if path.is_dir() else item.name)
                location.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(item, location)


def _allowed_imports():
    # Resolve the image's package list against the local environment. Other
    # installed SDKs must not hide missing dependencies in the slim image.
    manifest = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    selection = set(re.search(r"names=set\('([^']+)'\.split\(\)\)", DOCKERFILE)[1].split())
    api = {Requirement(item).name: item for item in manifest["dependency-groups"]["api"]}
    assert selection <= api.keys()
    pending = [Requirement(item) for item in manifest["project"]["dependencies"]]
    pending.extend(Requirement(api[name]) for name in selection)
    distributions = set()
    imports = set()
    while pending:
        item = pending.pop()
        name = canonicalize_name(item.name)
        if name in distributions or (item.marker and not item.marker.evaluate()):
            continue
        distributions.add(name)
        distribution = metadata.distribution(name)
        pending.extend(Requirement(dep) for dep in distribution.requires or ())
        for row in csv.reader((distribution.read_text("RECORD") or "").splitlines()):
            module = row[0].partition("/")[0].partition(".")[0]
            if module.isidentifier() or module.endswith("__mypyc"):
                imports.add(module)
    return sorted(imports)


def test_vm_worker_staging_can_construct_tools_and_agent_manager(tmp_path):
    image = tmp_path / "image"
    _stage(image)
    workspace = tmp_path / "workspace"
    workspace.mkdir()
    # Ensure safe-path mode excludes package lookalikes in the session directory.
    (workspace / "src.py").write_text('raise RuntimeError("Session code was imported")')
    env = {k: v for k, v in os.environ.items() if k.upper() in {"PATH", "SYSTEMROOT", "WINDIR", "LANG"}}
    env.update(PYTHONPATH=str(image), RUNTIME_ROOT=str(image), TASI_VM_WORKER="1", TASI_SKILLS_MOUNTED="1",
               WORKSPACE_BASE_PATH=str(tmp_path / "build-check"), CONFIG_FILE=str(tmp_path / "empty.yaml"),
               TMPDIR=str(tmp_path), TMP=str(tmp_path), TEMP=str(tmp_path),
               PYTHONIOENCODING="utf-8", PIP_NO_INDEX="1", OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1")
    program = r"""
import json, sys, sysconfig
from importlib.machinery import PathFinder
from pathlib import Path
image = Path(sys.path[0]).resolve()
allowed = set(json.loads(sys.stdin.read())) | sys.stdlib_module_names | {'src'}
# Load CPython's platform-specific _sysconfigdata module from the interpreter
# before any third-party packages are on sys.path. Its name varies by Linux ABI.
sysconfig.get_config_var("SOABI")
sys.path.extend(sys.argv[1:])

class OnlyImageModules:
    @staticmethod
    def find_spec(fullname, path, target=None):
        name = fullname.partition('.')[0]
        if name not in allowed:
            spec = PathFinder.find_spec(fullname, path)
            if spec and spec.origin and Path(spec.origin).resolve().is_relative_to(image):
                return spec
            raise ModuleNotFoundError(f'Not declared in worker image dependencies: {name}', name=name)

sys.meta_path.insert(0, OnlyImageModules)
from src.agent.vm.worker import SessionTools
from src.agent.vm.transfer import GuestFiles
from src.agent.agents_manager import AgentsManager
from src.agent.vm.packages import InstallPackageTool
from src.agent.vm.mcp_runtime import DiscoveredTool
from mcp.server.fastmcp import FastMCP

manager = AgentsManager('smoke')
assert {'LoopAgent','LiveAgent','WorkflowAgent'} <= manager._agentsDict.keys()
expected = {'python','shell','shell_output','shell_kill','read_file','write_file',
            'edit_file','apply_patch','list_dir','kb_search','install_package','search_files','inspect_artifact',
            'update_plan','present_files','web_search','web_fetch'}
tools = SessionTools(Path.cwd(), 'smoke', list(expected))
assert {t.name for t in tools.get_tools()} == expected
assert isinstance(tools.get_tools(['install_package'])[0], InstallPackageTool)
dynamic = DiscoveredTool('smoke', 'stdio', {'remote_name':'example', 'description':'', 'parameters':{}})
catalog = SessionTools(Path.cwd(), 'smoke', [dynamic.name], mcp_tools=[dynamic.manifest()])
assert [tool.name for tool in catalog.get_tools(['mcps.smoke'])] == [dynamic.name]
assert not SessionTools(Path.cwd(), 'smoke', []).get_tools()
skill = {'demo': {'SKILL.md': '---\nname: demo\ndescription: smoke\n---\nOffline test'}}
folder = Path.cwd() / '.skills' / 'demo'
folder.mkdir(parents=True)
(folder / 'SKILL.md').write_text(skill['demo']['SKILL.md'])
assert SessionTools(Path.cwd(), 'smoke', ['demo'], skill).get_tools(['skills.demo'])[0].type == 'skill'
for name, module in sys.modules.items():
    if name == 'src' or name.startswith('src.'):
        locations = [module.__file__] if module.__file__ else list(module.__path__)
        assert locations and all(Path(p).resolve().is_relative_to(image) for p in locations), name
"""
    packages = {sysconfig.get_path("purelib"), sysconfig.get_path("platlib")}
    result = subprocess.run([sys.executable, "-P", "-s", "-S", "-B", "-c", program, *packages],
                            cwd=workspace, env=env, input=json.dumps(_allowed_imports()), text=True,
                            encoding="utf-8", capture_output=True, timeout=45)
    assert result.returncode == 0, result.stderr
