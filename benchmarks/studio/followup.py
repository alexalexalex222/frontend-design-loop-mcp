"""Summarize the optional Neon storefront revision without pooling it with first passes."""

import argparse
import asyncio
import hashlib
import json
import sys
from pathlib import Path

from blind import order
from build import save
from playwright.sync_api import sync_playwright
from report import NAMES, card, public_text, read

from design_toolkit.server import run_gates


async def gate(folder):
    script = Path(__file__).resolve().with_name("file_budget.py")
    receipt = await run_gates(
        repo_path=str(folder),
        test_command=[sys.executable, "-I", str(script), "index.html", "--under", "30000"],
    )
    if receipt["test_return_code"] not in (0, 1):
        raise ValueError("Size check failed to run")
    return {key: receipt[key] for key in ("test_ok", "test_return_code", "test_stdout")}


def export(root, dest):
    case = root / "neon/shop"
    arms = order("neon", "shop")
    # Only read the byte counts. Never execute generated JavaScript in the gate.
    checks = {}
    for arm in arms:
        for stage in ("build", "revise"):
            folder = case / arm / stage
            if (folder / "index.html").is_file():
                checks[arm + "/" + stage] = asyncio.run(gate(folder))
    results = {}
    vote = read(case / "revise-vote.json")
    if vote.get("vote"):
        assert vote["order"] == list(arms)
        assert vote["hashes"] == [
            hashlib.sha256((case / arm / "revise" / (view + ".png")).read_bytes()).hexdigest()
            for arm in arms
            for view in ("desktop", "phone")
        ]
    rows = [
        "# What happens after a missed limit?",
        "",
        "All three Neon storefronts exceeded the 30,000-byte limit. We selected this case after seeing that outcome. "
        "Each method got one revision with its own first source, measured byte count, minimum reduction needed, "
        "browser results, original brief and both sets of phone and desktop screenshots. "
        "The direct method received no playbook. The other two received the corresponding "
        "vision and selection instructions. The 600-second limit stayed in place.",
        "",
        "This follow-up tests a recovery on one task. It does not change the first-pass results.",
        "",
        "We replayed the [file size check](../../benchmarks/studio/file_budget.py) with the toolkit's "
        "run_gates command after generation. It rejected "
        + str(sum(not c["test_ok"] for c in checks.values()))
        + " of "
        + str(len(checks))
        + " files across the two rounds. See the recorded exit codes below.",
        "",
        "| Method | First bytes | Revised bytes | Flow and replay | Below limit | Phone | Desktop |",
        "| --- | ---: | ---: | --- | --- | --- | --- |",
    ]
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        page = b.new_page()
        for i, arm in enumerate(arms):
            base = case / arm / "build"
            before = read(base / "receipt.json")
            r = card(page, case / arm / "revise", dest, f"revised-shop-{i}")
            assert before["html_hash"] == r["source_hash"]
            assert r["input_images"] == [
                hashlib.sha256((folder / f"{view}.png").read_bytes()).hexdigest()
                for folder in (base, root / "inputs/shop")
                for view in ("desktop", "phone")
            ]
            assert r["model_requested"] == before["model_requested"]
            if r.get("status") == "returned":
                assert checks[arm + "/revise"]["test_ok"] == r["inBudget"]
            results[arm] = r
            check = "Passed" if r["verified"] else "Incomplete or failed"
            size = f"{r['size']:,}" if r.get("size") else r.get("failure", "No return")
            under = "Yes" if r["inBudget"] else "No"
            links = [
                " · ".join(
                    f"[{label}]({r['images'][view + suffix]})"
                    for suffix, label in (("", "Opening"), ("-1", "After"))
                    if view + suffix in r["images"]
                )
                for view in ("phone", "desktop")
            ]
            rows.append(
                f"| {NAMES[arm]} | {before['size']:,} | {size} | {check} | {under} | {links[0]} | {links[1]} |"
            )
        b.close()
    if vote.get("vote"):
        pick = vote["vote"]["choice"]
        method = NAMES[arms["ABC".index(pick)]] if pick in ("A", "B", "C") else pick
        rows += [
            "",
            f"**Masked opening review · {method}**",
            "",
            public_text(vote["vote"]["reason"]),
        ]
        if vote.get("facts"):
            rows += ["", "**Claims flagged by the reviewer**", "", public_text(vote["facts"])]
    else:
        rows += ["", "No complete masked visual verdict."]
    rows += [
        "",
        "Astra 6.3 was the requested reviewer for a complete trio. This is a new comparison between the revised "
        "openings. It cannot determine whether the same reviewer would choose the revision over the first page.",
        "",
        "[See the first designs](shop.md) · [Revision measurements](followup.json) · [Study overview](README.md)",
        "",
    ]
    save(dest / "followup.md", "\n".join(rows))
    save(
        dest / "followup.json",
        json.dumps({"answers": results, "review": vote, "gate_replay": checks}, indent=2) + "\n",
    )


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("root", type=Path)
    cli.add_argument("dest", type=Path)
    args = cli.parse_args()
    export(args.root, args.dest)
