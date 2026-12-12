"""Regressions for checks that previously disagreed with the rendered page."""

import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

from design_toolkit.tools import preview, screenshots
from frontend_design_loop_mcp import setup


def test_headless_only_install_is_ready(tmp_path, monkeypatch):
    """A working headless shell need not have the full Chromium executable."""
    from contextlib import nullcontext

    import playwright.sync_api

    page = SimpleNamespace(set_content=lambda _: None, title=lambda: "Setup check")
    browser = SimpleNamespace(new_page=lambda: page, close=lambda: None)
    chromium = SimpleNamespace(
        executable_path=str(tmp_path / "missing-full-browser"), launch=lambda **opts: browser
    )
    monkeypatch.setattr(
        playwright.sync_api,
        "sync_playwright",
        lambda: nullcontext(SimpleNamespace(chromium=chromium)),
    )
    assert setup._check_playwright_ready()[0]


@pytest.mark.parametrize("second", ["Phone", "phone-interaction", "phone-viewport"])
def test_viewport_filenames_cannot_overwrite_each_other(second):
    with pytest.raises(ValueError, match="unique"):
        screenshots._viewports([{"label": "phone"}, {"label": second}])


async def test_overflow_cannot_disappear_from_initial_or_final_evidence(tmp_path):
    (tmp_path / "index.html").write_text(
        """<!doctype html><style>body{margin:0}#wide{width:850px}
        @media(min-width:600px){#wide{width:auto}}</style>
        <button onclick="document.querySelector('#wide').style.width =
            innerWidth < 600 ? 'auto' : '1200px'">Continue</button><div id="wide">Hello</div>""",
        encoding="utf-8",
    )
    server = Path(__file__).resolve().parents[1] / "scripts" / "preview_fixture.py"
    started = await preview.preview_start(
        command=[sys.executable, str(server), "{port}"], cwd=tmp_path, wait_timeout_s=15
    )
    try:
        assert started["status"] == "passed", started
        capture = await screenshots.capture_evidence(
            url=started["url"],
            out_dir=tmp_path / "proof",
            viewports=[{"label": "phone", "width": 375}, {"label": "laptop", "width": 900}],
            interactions=[{"action": "click", "selector": "button"}],
        )
        assert capture["status"] == "failed"
        first, second = capture["viewports"]
        for view in (first, second):
            assert view["checks"]["interactions"]["status"] == "passed"
            assert view["checks"]["overflow"]["status"] == "failed"
        assert first["checks"]["overflow"]["state"] == "initial"
        assert second["checks"]["overflow"]["state"] == "after_interactions"
    finally:
        if started.get("pid"):
            await preview.preview_stop(pid=started["pid"])


@pytest.mark.parametrize(
    "states,expected",
    [
        (["not_run", "passed"], "passed"),
        (["passed", "uncertain"], "uncertain"),
        (["uncertain", "failed"], "failed"),
        (["failed", "error"], "error"),
    ],
)
def test_combined_status(states, expected):
    assert screenshots._combined_status([{"status": s} for s in states]) == expected
