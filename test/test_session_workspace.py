"""Use private Linux mount namespaces and a disposable fake image, never the host root."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import shutil
import subprocess
import sys

import pytest

from src.agent.vm import session_root
from src.agent.vm.skill_mount import stage_skills


@pytest.mark.skipif(sys.platform != "linux" or not shutil.which("unshare"), reason="Linux namespaces required")
def test_concurrent_home_workspaces_are_session_local(tmp_path):
    namespace = ["unshare", "--user", "--map-root-user", "--mount", "--propagation", "private"]
    if subprocess.run([*namespace, "true"], capture_output=True).returncode:
        pytest.skip("Unprivileged private mount namespaces unavailable")
    image = tmp_path / "image"
    for directory in ("root", "home/agent", "workspace", "sessions/a/work", "sessions/b/work"):
        (image / directory).mkdir(parents=True)
    check = """
import errno, os, sys, runpy
from pathlib import Path
mount = runpy.run_path(sys.argv[1])['_session_workspace']
image, home, session, skills = sys.argv[2:]
os.chroot(image)
os.chdir('/sessions/' + session + '/work')
os.environ['TASI_SKILLS_SOURCE'] = skills
mount(Path(home))
target = Path.home() / 'workspace'
assert Path.cwd() == target and Path('/workspace').samefile(target)
for alias in (target, Path('/workspace')):
    manifest = alias / '.skills' / 'demo' / 'SKILL.md'
    assert manifest.read_text() == home + session
    try:
        (manifest.parent / 'tamper').write_text('unsafe')
    except OSError as exc:
        assert exc.errno == errno.EROFS
    else:
        raise AssertionError('Expected a read-only skill mount')
if home == '/home/agent':
    assert Path('relative').read_text() == Path('/workspace/absolute').read_text() == session
    assert Path('from_previous_turn').read_text() == 'root-' + session
else:
    Path('from_previous_turn').write_text('root-' + session)
Path('relative').write_text(session)
Path('/workspace/absolute').write_text(session)
assert (target / 'relative').read_text() == (target / 'absolute').read_text() == session
"""

    def verify(session):
        work = image / "sessions" / session / "work"
        with stage_skills(work, {"demo": {"SKILL.md": home + session}}) as source:
            subprocess.run([*namespace, sys.executable, "-I", "-B", "-c", check, session_root.__file__,
                            str(image), home, session, "/" + source.relative_to(image).as_posix()],
                           check=True, timeout=15)
        assert not (work / ".skills").exists() and not source.exists()

    for home in ("/root", "/home/agent"):
        with ThreadPoolExecutor(max_workers=2) as pool:
            list(pool.map(verify, ("a", "b")))
        for session in ("a", "b"):
            work = image / "sessions" / session / "work"
            assert (work / "relative").read_text() == (work / "absolute").read_text() == session
        assert not list((image / home.lstrip("/") / "workspace").iterdir())
        assert not list((image / "workspace").iterdir())
