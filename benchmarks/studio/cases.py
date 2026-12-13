"""Five fictional, dependency-free briefs and working reference implementations."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Brief:
    name: str
    goal: str
    content: str
    controls: tuple
    start: str
    checks: tuple
    state: str = ""
    render: str = ""

    def source(self):
        buttons = "".join(
            f'<button id="{key}" onclick="{code};draw()">{label}</button>'
            for key, label, code in self.controls
        )
        return f"""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>{self.name}</title>
<style>body{{max-width:46rem;margin:5vh auto;padding:1rem;font:18px/1.45 system-ui}}
button{{padding:.8rem;font:inherit;margin:4px}}output{{display:block;padding:1rem}}</style>
<main><h1>{self.name}</h1><p>{self.content}</p>{buttons}
<output id="result" aria-live="polite"></output></main>
<script>let cursorState={self.start};{self.state}
function draw(){{document.querySelector('#result').textContent={self.render or "cursorState"}}}
draw()</script></html>"""

    def brief(self):
        labels = ", ".join(f"#{a} ({b})" for a, b, _ in self.controls)
        return f"""Redesign {self.name}. {self.goal}
This is fictional. Preserve the provided facts and working flow. Controls {labels} must
remain visible, native, enabled, and operable by keyboard and touch, using the same IDs.
Keep #result as a visible live region with these literal state texts after these
actions in sequence: {list(self.checks)}. Keep every reachable state meaningful.
Design for 375px phones and 1280px desktops. You own the visual direction.
Deliver a polished standalone page with internal CSS and JavaScript. Use original
inline artwork if appropriate. No external requests, remote resources, storage,
popups, navigation, other files or service calls. Keep the source under 30 KB."""


CASES = {
    "shop": Brief(
        "Tide Table",
        "A ceramics collector deciding on a pair of cups wants to picture the glaze and know the exact total before adding to a local bag. Make the object feel tangible.",
        "Pair of hand-thrown nesting cups, 180 ml each. Salt $48, Kelp $54. A local bag preview only.",
        (
            ("kelp", "Kelp", "cursorState='Kelp · $54'"),
            ("salt", "Salt", "cursorState='Salt · $48'"),
            ("add", "Add pair", "cursorState='In bag · '+cursorState.replace('In bag · ','')"),
        ),
        "'Salt · $48'",
        (
            ("kelp", "Kelp · $54"),
            ("add", "In bag · Kelp · $54"),
            ("salt", "Salt · $48"),
            ("add", "In bag · Salt · $48"),
        ),
    ),
    "folio": Brief(
        "Iris Vale",
        "An art director has a minute to see the range of a fictional printmaker. Make the relationship between each artwork and the process unmistakable, including on a small screen.",
        "Night Ferry, 2025, indigo woodcut on mulberry paper. First Thaw, 2026, vermilion reduction linocut. Two prints.",
        (
            ("next", "Next print", "cursorState=1-cursorState"),
            ("detail", "Show process", "more=!more"),
        ),
        "0",
        (
            ("next", "First Thaw"),
            ("detail", "reduction linocut"),
            ("next", "Night Ferry"),
            ("detail", "woodcut"),
        ),
        "let more=false;",
        "['Night Ferry · woodcut','First Thaw · reduction linocut'][cursorState]+(more?[' · mulberry paper',' · vermilion'][cursorState]:'')",
    ),
    "saas": Brief(
        "Relay Desk",
        "On-call staff must triage an incident before the next shift. Let a tired operator see what is urgent, what changed and how to undo it.",
        "Queue of 3. Export delay P1 since 09:12, duplicate mail P2 since 09:30, logging lag P3 since 09:48. The only incident being assigned is Export delay. Local simulation.",
        (
            ("take", "Assign to me", "cursorState=true"),
            ("undo", "Undo assignment", "cursorState=false"),
        ),
        "false",
        (
            ("take", "Export delay · Mine"),
            ("undo", "Export delay · Unassigned"),
            ("take", "2 unassigned"),
        ),
        "",
        "'Export delay · '+(cursorState?'Mine · 2 unassigned':'Unassigned · 3 unassigned')",
    ),
    "story": Brief(
        "The Quiet Hour",
        "A field essay changes as the reader moves through a marsh at dawn. Give the prose room. Make the change of time felt and make returning to the opening effortless.",
        "A field note by Jo Finch. At 05:10, reeds scrape the hull. At 05:42, the black water turns to hammered tin. At 06:05, one heron lifts the horizon. Preserve the prose.",
        (
            ("later", "Read on", "cursorState=(cursorState+1)%3"),
            ("first", "Return to dawn", "cursorState=0"),
        ),
        "0",
        (("later", "hammered tin"), ("later", "one heron"), ("first", "reeds scrape")),
        "",
        "['05:10 · reeds scrape the hull.','05:42 · the black water turns to hammered tin.','06:05 · one heron lifts the horizon.'][cursorState]",
    ),
    "mixer": Brief(
        "Lab 12",
        "Give a beginner a small instrument for exploring interference. Draw two real sine waves and their sum. Make the physical relationship visible as they tune phase and amplitude, with a clear way back.",
        "Blue wave amplitude 1. Amber wave starts at amplitude 1 and phase 0 degrees. Advance by 90 degrees modulo 360. Toggle amber amplitude between 1 and 0.5. Reset restores both.",
        (
            ("phase", "Advance phase", "cursorState=(cursorState+90)%360"),
            ("gain", "Toggle amplitude", "amp=amp===1?0.5:1"),
            ("reset", "Reset", "cursorState=0;amp=1"),
        ),
        "0",
        (("phase", "90° · 1"), ("gain", "90° · 0.5"), ("phase", "180° · 0.5"), ("reset", "0° · 1")),
        "let amp=1;",
        "cursorState+'° · '+amp",
    ),
}
