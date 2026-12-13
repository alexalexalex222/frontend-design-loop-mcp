"""Opt-in CLI calls. Each folder is a single attempt. Preserve incomplete attempts."""

import argparse
import asyncio
import hashlib
import json
import re
import time
from pathlib import Path

from cases import CASES

from frontend_design_loop_core.config import load_config
from frontend_design_loop_core.providers import Message, ProviderFactory

ROUTES = {
    "astra": ("codex_cli", "gpt-6.3-astra"),
    "opus": ("claude_cli", "claude-opus-5-5"),
    "fable": ("claude_cli", "claude-fable-5-2"),
    "neon": ("agy_cli", "gemini-4-neon-xhigh"),
}


def save(p, value):
    p.parent.mkdir(parents=True, exist_ok=True)
    t = p.with_name(p.name + ".new")
    t.write_bytes(value if isinstance(value, bytes) else value.encode())
    t.replace(p)


def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()


def guidance(arm, previous, revision):
    if arm == "direct":
        return ""
    root = (
        previous
        if arm == "prior"
        else Path(__file__).resolve().parents[2] / "src/design_toolkit/playbooks"
    )
    names = ["vision_gate", "winner_selection"] if revision else ["solve", "creativity"]
    return "\n\n".join((root / f"{k}.md").read_text() for k in names)


def adapter(key):
    provider, model = ROUTES[key]
    api = ProviderFactory.get(provider, load_config())
    # A host executes the supplied playbooks. Never leak automated-mode overlays into the control.
    api._reasoning_overlay = lambda **kw: ""
    return (
        api,
        model,
        {
            "reasoning_profile": "xhigh",
            "auth_mode": "configured" if key == "neon" else "subscription",
            "timeout_s": 600,
        },
    )


async def attempt(root, previous, key, arm, slug, stage, timeout_s=600):
    info = CASES[slug]
    folder = root / key / slug / arm
    dest = folder / stage
    if (dest / "receipt.json").exists() or (dest / "started").exists():
        return
    revision = stage == "revise"
    ref = folder / "build" if revision else root / "inputs" / slug
    if revision and not (ref / "checks.json").exists():
        return
    source = (ref / "index.html").read_text()
    instructions = guidance(arm, previous, revision)
    photos = [ref / "desktop.png", ref / "phone.png"]
    evidence = "The attached desktop and phone views show the input page in that order."
    if revision:
        evidence += (
            " These are your first attempt. Here are its measured browser results: "
            + (ref / "checks.json").read_text()
        )
        size = len(source.encode("utf-8"))
        evidence += (
            f" The current document is {size:,} UTF-8 bytes. The hard limit is under 30,000."
            f" At least {max(0, size - 29999):,} bytes must come out."
            " Preserve verified behavior. Resolve failed requirements first. Check every new"
            " detail against the supplied facts. Leave margin for estimation error."
            " Improve the design where useful. Return KEEP alone to retain it unchanged."
        )
        photos += [root / "inputs" / slug / "desktop.png", root / "inputs" / slug / "phone.png"]
        evidence += " The final two images show the original desktop and phone."
    ask = f"""{info.brief()}

{instructions}

{evidence}
The harness owns files, browser checks and snapshots. Apply available guidance within
this assignment. Only inspect the supplied inputs. No commands, file edits, external
tools or commentary. Return the entire HTML document in your answer.

INPUT SOURCE
{source}"""
    api, model, kw = adapter(key)
    kw["timeout_s"] = timeout_s
    frames = [p.read_bytes() for p in photos]
    meta = {
        "model_requested": model,
        "timeout_s": timeout_s,
        "effort_requested": "xhigh",
        "stage": stage,
        "arm": arm,
        "case": slug,
        "prompt_hash": digest(ask),
        "source_hash": digest(source),
        "guidance_hash": digest(instructions),
        "input_images": [hashlib.sha256(data).hexdigest() for data in frames],
    }
    dest.mkdir(exist_ok=True, parents=True)
    try:
        with (dest / "started").open("x") as f:
            f.write(str(time.time()))
    except FileExistsError:
        return
    start = time.monotonic()
    print("start", key, slug, arm, stage, flush=True)
    try:
        answer = await api.complete_with_vision(
            messages=[Message(role="user", content=ask)],
            model=model,
            images=frames,
            **kw,
        )
        raw = answer.content.strip()
        save(dest / "response.txt", raw)
        seen = answer.raw_response["execution"]["observed"]
        meta["model_observed"] = seen.get("model")
        meta["effort_observed"] = seen.get("reasoning_profile")
        meta["read_count"] = len(seen.get("verified_image_reads", [])) or None
        match = re.search(r"(?is)(?:<!doctype html[^>]*>\s*)?<html\b.*?</html\s*>", raw)
        if revision and raw == "KEEP":
            html = source
        elif match:
            html = match[0]
        else:
            raise ValueError("No complete HTML response")
        save(dest / "index.html", html)
        meta.update(
            status="returned", kept=raw == "KEEP", html_hash=digest(html), size=len(html.encode())
        )
    except Exception as exc:
        meta.update(status="failed", kind=type(exc).__name__)
        save(dest / "failure.txt", str(exc)[:500])
    meta["seconds"] = round(time.monotonic() - start, 2)
    save(dest / "receipt.json", json.dumps(meta, indent=2))
    print("finish", key, slug, arm, stage, meta["status"], meta["seconds"], flush=True)
    return meta["status"]


async def run(args):
    root = args.root.resolve()
    for slug, info in CASES.items():
        source = root / "inputs" / slug / "index.html"
        if source.is_file():
            if source.read_text() != info.source():
                raise ValueError("Starting file changed. Use a fresh run root.")
        elif args.prepare:
            save(source, info.source())
        else:
            raise ValueError("Prepare and capture all five input pages first")
    if args.prepare:
        return
    if not args.track or not args.previous:
        raise SystemExit("Select an explicit track and previous playbook directory")
    failures = 0
    for slug in args.cases:
        for arm in args.arms:
            status = await attempt(
                root, args.previous, args.track, arm, slug, args.stage, args.timeout
            )
            if status == "failed":
                failures += 1
            elif status:
                failures = 0
            if failures >= 2:
                raise SystemExit("Two consecutive failures. Inspect the receipts.")


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--root", type=Path, required=True)
    cli.add_argument("--previous", type=Path)
    cli.add_argument("--track", choices=list(ROUTES))
    cli.add_argument("--cases", nargs="+", choices=list(CASES), default=list(CASES))
    cli.add_argument(
        "--arms", nargs="+", choices=["direct", "prior", "v2"], required=False, default=["direct"]
    )
    cli.add_argument("--stage", choices=["build", "revise"], default="build")
    cli.add_argument("--prepare", action="store_true")
    cli.add_argument("--timeout", type=int, default=600, help="Hard stop in seconds per attempt")
    asyncio.run(run(cli.parse_args()))
