"""Run the documented demo against the actual toolkit and local browser."""

import hashlib
import json
import subprocess
import sys
from pathlib import Path


def test_demo_reproduces_only_the_intended_failure(tmp_path):
    root = Path(__file__).resolve().parents[1]
    p = subprocess.run(
        [sys.executable, str(root / "scripts" / "demo.py"), "--out", str(tmp_path)],
        cwd=root,
        text=True,
        capture_output=True,
        timeout=120,
    )
    assert p.returncode == 0, p.stdout + p.stderr
    (report,) = tmp_path.glob("press-*/index.html")
    body = report.read_text(encoding="utf-8")
    results = {}
    for path in report.parent.glob("*/manifest.json"):
        capture = json.loads(path.read_text(encoding="utf-8"))
        results[capture["evidence_label"]] = {
            v["label"]: v["checks"]["interactions"]["status"] for v in capture["viewports"]
        }
        assert path.relative_to(report.parent).as_posix() in body
        assert len(capture["screenshots"]) == 4
        for shot in capture["screenshots"]:
            image = Path(shot["path"])
            assert hashlib.sha256(image.read_bytes()).hexdigest() == shot["sha256"]
            if shot["state"] == "after_interactions":
                assert image.relative_to(report.parent).as_posix() in body
    assert results == {
        "Before": {"mobile": "failed", "desktop": "passed"},
        "After": {"mobile": "passed", "desktop": "passed"},
    }
