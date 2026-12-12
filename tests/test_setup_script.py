"""Exercise the developer helper without touching Python environments or client settings."""

import os
import shutil
import subprocess
from pathlib import Path

import pytest


@pytest.mark.skipif(os.name == "nt" or not shutil.which("bash"), reason="POSIX developer script")
@pytest.mark.parametrize("flags", [[], ["--install-all-detected-clients"]])
def test_developer_setup_requires_explicit_config_install(tmp_path, flags):
    root = Path(__file__).resolve().parents[1]
    (tmp_path / "scripts").mkdir()
    script = tmp_path / "scripts" / "setup.sh"
    shutil.copyfile(root / "scripts" / "setup.sh", script)
    python = tmp_path / ".venv" / "bin" / "python"
    python.parent.mkdir(parents=True)
    python.write_text('#!/bin/sh\nprintf "%s\\n" "$*" >> calls\n')
    python.chmod(0o755)
    env = {k: v for k, v in os.environ.items() if not k.startswith("FDL_")}
    env.update(PYTHON=str(python), HOME=str(tmp_path))
    subprocess.run(["bash", str(script), *flags], cwd=tmp_path, env=env, check=True)
    calls = (tmp_path / "calls").read_text()
    assert ("--install-" in calls) == bool(flags)
    assert "--smoke" in calls
