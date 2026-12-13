"""Exercise desktop keyboard and mobile tap flows from an isolated in-memory origin."""

import argparse
import asyncio
import json
import re
from pathlib import Path

from build import save
from cases import CASES
from playwright.async_api import async_playwright, expect

ORIGIN = "https://fixture.invalid/"
POLICY = (
    "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; "
    "img-src data:; font-src data:; base-uri 'none'; form-action 'none'; frame-src 'none'; "
    "connect-src 'none'; object-src 'none'; worker-src 'none'; sandbox allow-scripts"
)


async def capture(browser, d, case, label, w, h, phone, *, audit=False):
    ctx = await browser.new_context(
        viewport={"width": w, "height": h},
        is_mobile=phone,
        has_touch=phone,
        accept_downloads=False,
        reduced_motion="reduce",
    )
    problems = []
    html = (d / "index.html").read_text()

    async def route(r):
        if r.request.url == ORIGIN and r.request.resource_type == "document":
            await r.fulfill(
                body=html,
                content_type="text/html; charset=utf-8",
                headers={"Content-Security-Policy": POLICY},
            )
        else:
            problems.append("external request")
            await r.abort()

    await ctx.route("**/*", route)
    t = await ctx.new_page()
    t.set_default_timeout(3000)
    t.on("pageerror", lambda exc: problems.append("page error"))
    t.on("console", lambda msg: problems.append("console error") if msg.type == "error" else None)
    t.on("popup", lambda tab: problems.append("popup"))

    async def snap(name):
        await t.wait_for_timeout(240)
        if await t.evaluate("document.documentElement.scrollWidth > innerWidth + 1"):
            problems.append("overflow " + name)
        if not audit and name in ("initial", "1", "end"):
            save(
                d / (label + ("" if name == "initial" else "-" + name) + ".png"),
                await t.screenshot(animations="disabled", timeout=6000),
            )

    count = 0
    try:
        await t.goto(ORIGIN, wait_until="domcontentloaded", timeout=8000)
        await snap("initial")
        for i, (key, expected) in enumerate(case.checks):
            btn = t.locator("#" + key)
            if audit:
                output = t.locator("#result")
                previous = await output.inner_text()
                if not await btn.evaluate(
                    "e => e.matches('button, input[type=button], input[type=submit]')"
                ):
                    problems.append("non-native control")
                if not await output.evaluate(
                    "e => ['polite', 'assertive'].includes(e.getAttribute('aria-live')) || "
                    "(e.getAttribute('aria-live') !== 'off' && e.matches('output, [role=status], [role=alert]'))"
                ):
                    problems.append("missing live region")
            if phone:
                await btn.tap()
            else:
                # Require keyboard reachability rather than programmatic focus.
                for _ in range(20):
                    if await t.evaluate("id=>document.activeElement.id===id", key):
                        break
                    await t.keyboard.press("Tab")
                else:
                    raise ValueError("unreachable by Tab")
                await t.keyboard.press("Enter")
            await expect(t.locator("#result")).to_contain_text(
                re.compile(re.escape(expected), re.I), timeout=2200, use_inner_text=True
            )
            if not await t.locator("#result").is_visible():
                raise ValueError("hidden result")
            if audit:
                await expect(output).not_to_have_text(previous, timeout=2000, use_inner_text=True)
            count += 1
            await snap(str(i + 1))
        await snap("end")
    except Exception as e:
        problems.append("step " + str(count + 1) + " " + type(e).__name__)
    finally:
        await ctx.close()
    return {"steps": count, "expected": len(case.checks), "problems": sorted(set(problems))[:10]}


async def main(root, audit=False):
    record = "audit.json" if audit else "checks.json"
    async with async_playwright() as pw:
        b = await pw.chromium.launch()
        for f in sorted(root.glob("**/index.html")):
            d = f.parent
            if (d / record).exists():
                continue
            k = d.name if d.parent.name == "inputs" else d.parent.parent.name
            if k not in CASES:
                continue
            results = await asyncio.gather(
                *(
                    capture(b, d, CASES[k], *v, audit=audit)
                    for v in [("desktop", 1280, 820, False), ("phone", 375, 812, True)]
                )
            )
            data = dict(zip(["desktop", "phone"], results))
            save(d / record, json.dumps(data))
            print(d.relative_to(root), results, flush=True)
        await b.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument(
        "--audit",
        action="store_true",
        help="Replay native controls, state changes and live region checks",
    )
    args = parser.parse_args()
    asyncio.run(main(args.root, args.audit))
