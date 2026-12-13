"""A GitHub-readable companion to the offline comparison viewer."""

import html

from build import save
from cases import CASES


def make_pages(dest, data, results):
    def picture(info, view, label):
        path = info["images"].get(view)
        if path:
            return f"[![{label}]({path})]({path})"
        return "No capture"

    def text(value):
        return html.escape(value).replace("|", "&#124;").replace("[", "&#91;").replace("!", "&#33;")

    for slug, case in CASES.items():
        rows = [
            f"# {case.name}",
            "",
            case.goal,
            "",
            case.content,
            "",
            "[Study overview](README.md) · [Test protocol](../../benchmarks/studio/README.md)",
            "",
        ]
        for d in (d for d in data if d["slug"] == slug):
            rows += [
                f"## {d['model']}",
                "",
                f"[Original phone view]({d['original']['images']['phone']}) · "
                f"[Original desktop view]({d['original']['images']['desktop']})",
                "",
            ]
            opts = d["options"]
            if any(o["images"] for o in opts):
                rows += [
                    "| A | B | C |",
                    "| --- | --- | --- |",
                    "| "
                    + " | ".join(picture(o, "phone", label) for label, o in zip("ABC", opts))
                    + " |",
                    "| "
                    + " | ".join(
                        " · ".join(
                            f"[{label}]({o['images'][view]})"
                            for label, view in (
                                ("Desktop", "desktop"),
                                ("Phone after", "phone-1"),
                                ("Desktop after", "desktop-1"),
                            )
                            if view in o["images"]
                        )
                        for o in opts
                    )
                    + " |",
                    "",
                ]
            else:
                rows += ["No pages rendered in this group.", ""]
            rows += [
                "<details><summary>Reveal methods and results</summary>",
                "",
                "| Option | Method | Time | Browser flow | Additional checks | Source bytes |",
                "| --- | --- | ---: | --- | --- | ---: |",
            ]
            for label, o in zip("ABC", opts):
                if o.get("status") == "returned":
                    flow = "Passed" if o["passed"] else "Failed"
                    audit = "Passed" if o["verified"] else "Incomplete or failed"
                    size = f"{o['size']:,}" + ("" if o["inBudget"] else " over")
                else:
                    flow = o.get("failure", "No return")
                    audit = size = "—"
                elapsed = f"{o['seconds']:.1f}s" if o.get("seconds") else "—"
                rows.append(f"| {label} | {o['method']} | {elapsed} | {flow} | {audit} | {size} |")
            rows += [""]
            j = d["judge"]
            if j:
                if not all(o["onTime"] for o in opts):
                    rows += [
                        "Supplemental result with late returns, excluded from ten-minute totals.",
                        "",
                    ]
                rows += [f"**Visual review · {text(j['choice'])}**", "", text(j["reason"]), ""]
                if j.get("facts"):
                    rows += [
                        "**Reviewer flags**",
                        "",
                        text(j["facts"]),
                        "",
                        "**Source check**",
                        "",
                        text(d["sourceNote"]),
                        "",
                    ]
            else:
                rows += ["No complete visual verdict.", ""]
            rows += ["</details>", ""]
        save(dest / (slug + ".md"), "\n".join(rows))
    rows = [
        "# Five redesigns, three ways",
        "",
        "Pick a brief to inspect the actual screenshots on GitHub. Open `index.html` locally for the "
        "interactive version. Choose before revealing the methods. The offline viewer keeps your choices in the current tab.",
        "",
        *[f"- [{c.name}]({slug}.md) · {c.goal}" for slug, c in CASES.items()],
        "",
        f"The study records {results['attempts']} attempts across four requested model routes. Each group compares "
        "one-pass answers from a direct brief, the previous playbooks and the V2 playbooks. "
        "The [separate automated example](../../examples/north-window/README.md) tests the controller.",
        "",
    ]
    for key, title in [
        ("within_600s", "Within ten minutes"),
        ("including_late", "Including late returns"),
    ]:
        table = results[key]
        rows += [
            f"## {title}",
            "",
            f"A separate model reviewed {table['reviewed']} complete groups of three. Each preference concerns the opening screenshots only. "
            "The other columns count pages from all attempts. A preference can go to a page that failed a requirement.",
            "",
            "| Method | Returned | Flow | Flow and replay | Plus size limit | Preferences | Preferences also passing these checks |",
            "| --- | ---: | ---: | ---: | ---: | ---: | ---: |",
        ]
        for arm, heading in (
            ("direct", "Direct"),
            ("prior", "Prior toolkit"),
            ("v2", "V2 toolkit"),
        ):
            fields = table["methods"][arm]
            rows.append("| " + heading + " | " + " | ".join(str(n) for n in fields.values()) + " |")
        rows += [""]
    rows += [
        "The additional replay checks live-region markup, native controls and changing output text. "
        "Neither table verifies every claim, establishes human preference or measures conversion. "
        "The second table includes the first. Three Fable groups and two Astra groups could continue to 1,200 seconds after early timeouts. "
        "No timed-out attempt was regenerated to fill a gap.",
        "",
        "[Neon storefront follow-up](followup.md) · [Test protocol and limitations](../../benchmarks/studio/README.md) · [Totals](totals.json) · [Trial data](data.js)",
        "",
    ]
    save(dest / "README.md", "\n".join(rows))
