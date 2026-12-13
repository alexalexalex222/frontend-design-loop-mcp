"""Run the opt-in, two-direction example against an isolated user-provided clone."""

import argparse
import asyncio
import json
import os
import sys
from pathlib import Path

from frontend_design_loop_core.mcp_code_server import frontend_design_loop_design

ROOT = Path(__file__).resolve().parents[2]
GOAL = """Redesign this single fictional invitation so a first-time stargazer can picture the two viewing experiences and immediately know when to arrive. Keep all facts, times, labels and working choices. The art should be specific to this night. No additional claims. Use complete inline CSS and original compact artwork in index.html only. Keep this one quiet, exceptionally well-composed screen on desktop and phone. Target under 6500 bytes. Never load external resources. Preserve #early and #late as accessible buttons. Keep the exact #answer logic and live announcement. Only make changes in index.html. Use concise notes."""


async def main(repo, out):
    if not (repo / ".git").is_dir() or set(p.name for p in repo.iterdir()) != {
        ".git",
        "index.html",
    }:
        raise ValueError("Use a dedicated clean repository containing only the original index.html")
    if (repo / "index.html").read_text(encoding="utf-8") != (
        ROOT / "examples/north-window/initial.html"
    ).read_text(encoding="utf-8"):
        raise ValueError("Expected the original invitation")
    if out.is_relative_to(repo):
        raise ValueError("Use a separate results directory")
    out.mkdir(parents=True, exist_ok=False)
    os.environ["FRONTEND_DESIGN_LOOP_MCP_OUT_DIR"] = str(out)
    result = await frontend_design_loop_design(
        repo_path=str(repo),
        goal=GOAL,
        design_scope="redesign",
        provider="claude_cli",
        model="claude-opus-5-5",
        builder_effort="xhigh",
        planner_provider="claude_cli",
        planner_model="claude-fable-5-2",
        planner_effort="xhigh",
        vision_provider="codex_cli",
        vision_model="gpt-6.3-astra",
        judge_effort="xhigh",
        refiner_effort="xhigh",
        max_candidates=2,
        candidate_concurrency=1,
        native_edit_timeout_s=1200,
        max_vision_fix_rounds=1,
        max_fix_rounds=0,
        context_files=["index.html"],
        auto_context_mode="off",
        preview_command=[sys.executable, str(ROOT / "scripts/preview_fixture.py"), "{port}"],
        preview_url="http://127.0.0.1:{port}/index.html",
        test_command=[
            sys.executable,
            str(Path(__file__).with_name("north_window_gate.py").resolve()),
        ],
        viewports=[
            dict(label="mobile", width=375, height=812),
            dict(label="desktop", width=1280, height=820),
        ],
        interaction_steps=[
            dict(action="click", selector="#late"),
            dict(action="expect_text", selector="#answer", value="8:40 PM · Arrive 8:30 PM"),
        ],
    )
    tmp = out / "result.json.new"
    tmp.write_text(json.dumps(result, indent=2), encoding="utf-8")
    tmp.replace(out / "result.json")
    print(result["decision"]["outcome"], result["run_dir"])


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--repo", type=Path, required=True)
    cli.add_argument("--out", type=Path, required=True)
    args = cli.parse_args()
    asyncio.run(main(args.repo.resolve(), args.out.resolve()))
