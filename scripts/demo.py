"""Run the same assertion against a broken and a repaired local fixture."""

import argparse
import asyncio
import hashlib
import html
import sys
import tempfile
from pathlib import Path

from design_toolkit.tools.preview import preview_start, preview_stop
from design_toolkit.tools.screenshots import capture_evidence

HERE = Path(__file__).resolve().parent
EXAMPLE = HERE.parent / "examples" / "press"
BUG = "  if (window.innerWidth < 500) return;"
VIEWS = [
    {"label": "mobile", "width": 375, "height": 620},
    {"label": "desktop", "width": 1200, "height": 740},
]
STEPS = [
    {"action": "click", "selector": "button"},
    {"action": "expect_text", "selector": "output", "value": "10 AM selected"},
]


def verify(result, *, broken):
    """Only the mobile text assertion may fail, and only in the first run."""
    views = result["viewports"]
    if [v["label"] for v in views] != [v["label"] for v in VIEWS]:
        raise RuntimeError("Missing or unexpected viewport")
    for view in views:
        name = view["label"]
        checks = view["checks"]
        expected = "failed" if broken and name == "mobile" else "passed"
        steps = checks["interactions"]["steps"]
        expected_steps = [("click", "passed"), ("expect_text", expected)]
        if (
            view["status"] != expected
            or [(s["action"], s["status"]) for s in steps] != expected_steps
            or any(c["status"] != "passed" for k, c in checks.items() if k != "interactions")
        ):
            raise RuntimeError(f"Unexpected {name} result. Inspect {result['manifest_path']}")
    for shot in result["screenshots"]:
        if hashlib.sha256(Path(shot["path"]).read_bytes()).hexdigest() != shot["sha256"]:
            raise RuntimeError("Screenshot changed after capture")


def report(folder, results):
    """Use the actual after-click screenshots, with local links to the raw checks."""
    sections = []
    for view in VIEWS:
        label = view["label"]
        panels = []
        for stage, result in results.items():
            path = Path(result["manifest_path"])
            shot = next(
                s
                for s in result["screenshots"]
                if s["label"] == label and s["state"] == "after_interactions"
            )
            image = Path(shot["path"]).relative_to(folder).as_posix()
            status = next(v["status"] for v in result["viewports"] if v["label"] == label)
            panels.append(
                f'<figure><figcaption>{stage} <b class="{status}">{status}</b></figcaption>'
                f'<a href="{html.escape(image)}"><img src="{html.escape(image)}" '
                f'alt="{stage}, {label}, after clicking Choose 10 AM. Selection check {status}."></a>'
                f'<a href="{path.relative_to(folder).as_posix()}">View checks</a></figure>'
            )
        sections.append(
            f"<section><h2>{label.capitalize()} · {view['width']} px</h2>"
            f"<div>{''.join(panels)}</div></section>"
        )
    template = (EXAMPLE / "report.html").read_text(encoding="utf-8")
    page = folder / "index.html"
    tmp = page.with_suffix(".html.new")
    tmp.write_text(template.replace("<!-- results -->", "\n".join(sections)), encoding="utf-8")
    tmp.replace(page)
    return page


async def run(output):
    original = (EXAMPLE / "index.html").read_text(encoding="utf-8")
    if original.count(BUG) != 1:
        raise RuntimeError("Expected one deliberate mobile bug in the fixture")
    output.mkdir(parents=True, exist_ok=True)
    folder = Path(tempfile.mkdtemp(prefix="press-", dir=output.resolve()))
    print(f"Evidence: {folder}")
    results = {}
    with tempfile.TemporaryDirectory() as tmp:
        site = Path(tmp)
        (site / "index.html").write_text(original, encoding="utf-8")
        (site / "fixed.html").write_text(original.replace(BUG, ""), encoding="utf-8")
        preview = await preview_start(
            command=[sys.executable, str(HERE / "preview_fixture.py"), "{port}"], cwd=site
        )
        if preview["status"] != "passed":
            raise RuntimeError(f"Local preview failed: {preview.get('error')}")
        try:
            for stage, route in (("Before", "index.html"), ("After", "fixed.html")):
                result = await capture_evidence(
                    url=f"{preview['url']}/{route}",
                    out_dir=folder,
                    evidence_label=stage,
                    asset_policy="same_origin",
                    viewports=VIEWS,
                    interactions=STEPS,
                    timeout_ms=4000,
                )
                results[stage] = result
                for view in result["viewports"]:
                    print(f"{stage:6} {view['label']:8} {view['status']}")
                verify(result, broken=stage == "Before")
        finally:
            stopped = await preview_stop(pid=preview["pid"])
            if not stopped["ok"]:
                raise RuntimeError("Demo preview did not shut down")
    page = report(folder, results)
    print("PASS: reproduced the phone-only failure and verified the one-line fix.")
    print(page.as_uri())
    return page


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=Path("out/demo"))
    try:
        asyncio.run(run(parser.parse_args().out))
    except (OSError, RuntimeError, ValueError) as error:
        raise SystemExit(str(error)) from error
