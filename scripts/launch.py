"""
Plugin launcher for agentic-discovery.

Usage (from commands): python "${CLAUDE_PLUGIN_ROOT}/scripts/launch.py" <run.py args...>

First run creates a private virtualenv in ~/.agentic-discovery/venv and installs
requirements.txt (re-installs only when requirements.txt changes). Then it runs run.py
inside that venv, so teammates only need Python 3.10+ on PATH. Stdlib only.
"""
from __future__ import annotations

import hashlib
import os
import subprocess
import sys
import venv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HOME = Path(os.getenv("DISCOVERY_HOME", str(Path.home() / ".agentic-discovery")))
VENV = HOME / "venv"
STAMP = HOME / ".requirements.sha256"


def _venv_python() -> Path:
    return VENV / ("Scripts/python.exe" if os.name == "nt" else "bin/python")


def _ensure_env() -> Path:
    if sys.version_info < (3, 10):
        sys.exit("agentic-discovery needs Python 3.10+ (found %s)" % sys.version.split()[0])
    HOME.mkdir(parents=True, exist_ok=True)
    py = _venv_python()
    if not py.exists():
        print("[agentic-discovery] First run: creating private environment...", file=sys.stderr)
        venv.EnvBuilder(with_pip=True).create(str(VENV))
    req = ROOT / "requirements.txt"
    digest = hashlib.sha256(req.read_bytes()).hexdigest()
    if not STAMP.exists() or STAMP.read_text().strip() != digest:
        print("[agentic-discovery] Installing dependencies (once)...", file=sys.stderr)
        subprocess.check_call([str(py), "-m", "pip", "install", "--quiet", "-r", str(req)])
        STAMP.write_text(digest)
    sample_db = ROOT / "sample" / "sample.db"
    if not sample_db.exists() and (ROOT / "sample" / "create_sample_db.py").exists():
        subprocess.call([str(py), str(ROOT / "sample" / "create_sample_db.py")], stdout=subprocess.DEVNULL)
    return py


def main() -> int:
    py = _ensure_env()
    if sys.argv[1:2] == ["test"]:
        return subprocess.call([str(py), "-m", "unittest", "discover", "tests", "-v"], cwd=str(ROOT), env=dict(os.environ, DISCOVERY_HOME=str(HOME), PYTHONIOENCODING="utf-8", PYTHONUTF8="1"))
    env = dict(os.environ, DISCOVERY_HOME=str(HOME), PYTHONIOENCODING="utf-8", PYTHONUTF8="1")
    return subprocess.call([str(py), str(ROOT / "run.py"), *sys.argv[1:]], env=env, cwd=str(ROOT))


if __name__ == "__main__":
    sys.exit(main())
