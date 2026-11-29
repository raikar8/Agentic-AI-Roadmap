"""Run model-written (or downloaded) code in a separate process: temp dir, timeout, isolated mode, minimal env.

Works the same on Windows and Linux. Limits you must know: it does NOT block network access or reading files your
user can read. For untrusted code at scale use a container (Docker Desktop with WSL 2) or a managed code-execution
tool.
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path


@dataclass
class SandboxResult:
    returncode: int
    stdout: str
    stderr: str
    timed_out: bool = False


def run_python(script: str | Path, args: list[str] | None = None, files: list[Path] | None = None,
               timeout: float = 120, max_output: int = 200_000) -> SandboxResult:
    """Copy `script` (a path, or source code text) and `files` into a fresh temp dir and run it with `python -I`."""
    with tempfile.TemporaryDirectory(prefix="crew_sbx_") as d:
        dp = Path(d)
        if isinstance(script, Path) or (isinstance(script, str) and Path(script).suffix == ".py" and Path(script).exists()):
            src = Path(script)
            target = dp / src.name
            shutil.copy(src, target)
        else:
            target = dp / "main.py"
            target.write_text(str(script), encoding="utf-8")
        for f in files or []:
            shutil.copy(f, dp / Path(f).name)
        env = {k: os.environ[k] for k in ("PATH", "SYSTEMROOT", "TEMP", "TMP") if k in os.environ}  # no API keys
        try:
            r = subprocess.run([sys.executable, "-I", str(target), *(args or [])], cwd=dp, capture_output=True,
                               text=True, timeout=timeout, env=env)
            return SandboxResult(r.returncode, r.stdout[-max_output:], r.stderr[-max_output:])
        except subprocess.TimeoutExpired as e:
            return SandboxResult(-1, (e.stdout or "")[-max_output:] if isinstance(e.stdout, str) else "",
                                 "timeout", True)
