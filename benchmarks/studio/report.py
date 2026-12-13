"""Publish only screenshots and a bounded set of non-sensitive measurements."""

import argparse
import hashlib
import json
import re
from pathlib import Path

from blind import ARMS, order
from build import ROUTES, save
from cases import CASES
from markdown import make_pages
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
NAMES = {"direct": "Direct", "prior": "Prior toolkit", "v2": "V2 toolkit"}
SIZES = {"phone": (375, 812), "desktop": (1280, 820)}
MODELS = {"neon": "Gemini 4 Neon", "opus": "Opus 5.5", "astra": "Astra 6.3", "fable": "Fable 5.2"}


def read(p):
    return json.loads(p.read_text()) if p.is_file() else {}


def public_text(text):
    if (
        not isinstance(text, str)
        or len(text) > 1800
        or re.search(
            r"/Users/|/private/|file:|https?://|@[a-zA-Z]|[<>]|sk-|github_pat_", text, re.I
        )
    ):
        raise ValueError("Review requires manual inspection")
    return text


def card(page, source, dest, identifier):
    receipt = read(source / "receipt.json")
    checks = read(source / "checks.json")
    info = {
        k: receipt[k]
        for k in (
            "status",
            "kind",
            "seconds",
            "model_requested",
            "model_observed",
            "effort_requested",
            "effort_observed",
            "input_images",
            "read_count",
            "prompt_hash",
            "source_hash",
            "guidance_hash",
            "html_hash",
            "size",
        )
        if k in receipt
    }
    if receipt.get("status") == "returned":
        if hashlib.sha256((source / "index.html").read_bytes()).hexdigest() != info["html_hash"]:
            raise ValueError("Returned HTML no longer matches its receipt")
        for field in ("model", "effort"):
            if info.get(field + "_observed") not in (None, info[field + "_requested"]):
                raise ValueError("Route mismatch in receipt")
    if receipt.get("status") == "failed":
        error = (source / "failure.txt").read_text()
        info["failure"] = "Timed out" if "timed out" in error else info.get("kind", "No return")
    info["checks"] = checks
    info["audit"] = read(source / "audit.json")
    info["timeout"] = receipt.get("timeout_s", 600)
    info["onTime"] = info.get("status") == "returned" and info["seconds"] <= 600
    info["images"] = {}
    for view, (w, h) in SIZES.items():
        for suffix in ("", "-1"):
            name = view + suffix
            image = source / (name + ".png")
            if not image.exists():
                continue
            path = dest / "captures" / (identifier + "-" + name + ".jpg")
            if not path.exists() or image.stat().st_mtime > path.stat().st_mtime:
                page.set_viewport_size({"width": w, "height": h})
                page.goto(image.resolve().as_uri())
                if not page.evaluate(
                    "document.images.length===1 && document.images[0].naturalWidth===innerWidth && document.images[0].naturalHeight===innerHeight"
                ):
                    raise ValueError("Unexpected screenshot dimensions")
                page.evaluate(
                    "document.body.style='margin:0';document.images[0].style='display:block;margin:0;width:100%;height:100%;'"
                )
                save(path, page.screenshot(type="jpeg", quality=88))
            info["images"][name] = str(path.relative_to(dest).as_posix())
    info["passed"] = all(
        checks.get(v) and not checks[v]["problems"] and checks[v]["steps"] == checks[v]["expected"]
        for v in SIZES
    )
    info["inBudget"] = info.get("size", 30000) < 30000
    info["verified"] = info["passed"] and all(
        info["audit"].get(v)
        and not info["audit"][v]["problems"]
        and info["audit"][v]["steps"] == info["audit"][v]["expected"]
        for v in SIZES
    )
    return info


def export(root, dest):
    data = []
    dest.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page()
        for slug, case in CASES.items():
            original = card(page, root / "inputs" / slug, dest, slug)
            for key in ROUTES:
                folder = root / key / slug
                labels = order(key, slug)
                options = []
                for n, arm in enumerate(labels):
                    entry = card(page, folder / arm / "build", dest, f"{key}-{slug}-{n}")
                    if entry.get("status"):
                        if entry["model_requested"] != ROUTES[key][1]:
                            raise ValueError("Unexpected track")
                        if (
                            entry["source_hash"]
                            != hashlib.sha256(case.source().encode()).hexdigest()
                        ):
                            raise ValueError("Starting source mismatch")
                        if entry["input_images"] != [
                            hashlib.sha256(
                                (root / "inputs" / slug / (s + ".png")).read_bytes()
                            ).hexdigest()
                            for s in ("desktop", "phone")
                        ]:
                            raise ValueError("Starting pixels mismatch")
                    options.append(dict(entry, arm=arm, method=NAMES[arm]))
                v = read(folder / "build-vote.json")
                judge = None
                if v.get("vote"):
                    assert list(labels) == v["order"]
                    assert v["hashes"] == [
                        hashlib.sha256(
                            (folder / arm / "build" / (label + ".png")).read_bytes()
                        ).hexdigest()
                        for arm in labels
                        for label in ("desktop", "phone")
                    ]
                    judge = {k: public_text(value) for k, value in v["vote"].items()}
                    judge.update(
                        reviewer=v["reviewer_requested"],
                        reviewer_observed=v.get("reviewer_observed"),
                        read_count=v.get("read_count"),
                        facts=public_text(v.get("facts", "")),
                    )
                if judge and judge["reviewer_observed"] not in (None, judge["reviewer"]):
                    raise ValueError("Reviewer mismatch")
                data.append(
                    dict(
                        key=key,
                        model=MODELS[key],
                        slug=slug,
                        title=case.name,
                        brief=case.goal,
                        facts=case.content,
                        sourceNote=(
                            f"The original supplied the name {case.name}. "
                            + {
                                "saas": "The working fixture starts with all three unassigned. Its assignment button assigns Export delay to the current user and the other two stay unassigned.",
                                "folio": "The source identifies the artist and the two processes. It gives no edition numbers or detailed carving instructions.",
                                "shop": "The input specifies two glaze names and prices, capacity and hand throwing. It gives no exact color, height, clay body or firing process.",
                                "story": "The source specifies Jo Finch and three timed observations. Other narrative details are additions.",
                                "mixer": "Lab 12 is the original title. The fixture defines phase and amplitude changes but contains no rendered wave plot.",
                            }[slug]
                        ),
                        original=original,
                        action=case.checks[0][0],
                        review_error=v.get("error"),
                        options=options,
                        judge=judge,
                    )
                )
        browser.close()
    data.sort(key=lambda d: (not d["judge"], -sum(bool(o["images"]) for o in d["options"])))
    save(
        dest / "data.js", "window.STUDY = " + json.dumps(data, ensure_ascii=False, indent=1) + ";\n"
    )
    save(dest / "index.html", (HERE / "viewer.html").read_text())

    def summary(include_late):
        trios = [
            d for d in data if d["judge"] and all(o["onTime"] or include_late for o in d["options"])
        ]
        rows = {}
        for arm in ARMS:
            cells = [
                o
                for d in data
                for o in d["options"]
                if o["arm"] == arm
                and o.get("status") == "returned"
                and (o["onTime"] or include_late)
            ]
            picks = [
                d
                for d in trios
                if d["judge"]["choice"] in ("A", "B", "C")
                and d["options"]["ABC".index(d["judge"]["choice"])]["arm"] == arm
            ]
            rows[arm] = {
                "returned": len(cells),
                "flow": sum(c["passed"] for c in cells),
                "audit": sum(c["verified"] for c in cells),
                "audit_and_bytes": sum(c["verified"] and c["inBudget"] for c in cells),
                "preferences": len(picks),
                "preferences_with_audit_and_bytes": sum(
                    o["verified"] and o["inBudget"]
                    for d in picks
                    for o in d["options"]
                    if o["arm"] == arm
                ),
            }
        return {"reviewed": len(trios), "methods": rows}

    results = {
        "attempts": sum("status" in o for d in data for o in d["options"]),
        "within_600s": summary(False),
        "including_late": summary(True),
    }
    save(dest / "totals.json", json.dumps(results, indent=2) + "\n")
    make_pages(dest, data, results)
    print(json.dumps(results))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("dest", type=Path)
    args = parser.parse_args()
    export(args.root, args.dest)
