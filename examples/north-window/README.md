# North Window

A fictional observatory offers two telescope sessions. The visitor needs to
choose an experience and remember when to arrive. **For the 8:40 PM session
they have to arrive at 8:30 PM.**

Open [initial.html](initial.html) and [index.html](index.html) from a local clone.
Choose the Moon, switch to the double stars, then go back. The two files run
offline. No booking is made.

![The same selected session in three versions](decision.png)

## Which change was worth keeping?

Fable 5.2 proposed two approaches, a pair of eyepieces and a timeline of both
sessions. Opus 5.5 built them in separate worktrees. The designs converged more
than the plans suggested. Both use circular telescope views. The second also
uses a scaled timeline, a rooftop silhouette and a different desktop layout.

| | First approach | Second approach |
| --- | --- | --- |
| Result to try | [Selected page](index.html) | [Other finalist](horizon.html) |
| Opening on a phone | [Eyepieces](captures/settled-arrival-mobile.png) | [Timeline](captures/settled-horizon-mobile.png) |
| After choosing Double stars | [Phone](captures/settled-arrival-mobile-interaction.png) · [Desktop](captures/settled-arrival-desktop-interaction.png) | [Phone](captures/settled-horizon-mobile-interaction.png) · [Desktop](captures/settled-horizon-desktop-interaction.png) |
| Delivered size | 5,017 bytes | 5,624 bytes |

The original text, two first attempts and two revisions were captured at
375 × 812 and 1280 × 820. The two first attempts and their revisions all
scored **8/10**. They led to two different decisions.

- **Keep the first revision.** It separated the start and arrival times on
  different lines and highlighted the selected view. The reviewer preferred it
  over the [first version](captures/eyepieces-mobile-interaction.png).
- **Roll the second revision back.** Its [phone layout](captures/overflow-mobile-interaction.png)
  measured 380 pixels across in a 375-pixel viewport, both before and after
  selection. The controller restored the previous code and images.

An anonymous comparison preferred the first approach. We applied both patches
to fresh copies and replayed the choices at 320, 375, 768 and 1280 pixels.
A timing error surfaced during that replay. The timeline's
[original capture](captures/horizon-mobile-interaction.png) was taken during
a 300 ms transition. The [settled capture](captures/settled-horizon-mobile-interaction.png)
shows the actual gold selection. The capture tool now waits for finite motion
with a bounded timeout. A new anonymous comparison of both final pages still
preferred the first for its clearer arrival time.

[Render hashes, overflow measurements, comparisons and replay evidence](final.json)

These are requests for xhigh effort. The Claude CLI confirmed the builder and
planner model IDs. We requested Astra 6.3 for review. The CLI did not confirm
the served reviewer model or effective effort. The recommendations are model
opinions. The browser checks establish behavior on these paths. We did not test
visitor recall or booking completion.

## Earlier pilot

![First pilot, including the selection markers](progression.png)

[Try the earlier result](pilot.html).

The source invitation worked. Its text-only buttons gave little sense of
what someone would see through the eyepiece. The first design illustrated
each choice and gave the arrival time a line of its own. The reviewer
questioned whether the illustrations looked interactive. The revision
added small selection markers and stabilized the layout.

The first design and the revision each received **8.0** from the visual
reviewer. A separate comparison with hidden revision labels preferred the
revision for its clearer selection affordance. The result demonstrates that
the loop can distinguish two equal scores. It does not establish that
real visitors found the controls faster.

| Capture | Original | First design | Revision |
| --- | --- | --- | --- |
| Phone | [Open](captures/original-mobile.png) | [Open](captures/built-mobile.png) | [Open](captures/revised-mobile.png) |
| Phone after choice | [Open](captures/original-mobile-interaction.png) | [Open](captures/built-mobile-interaction.png) | [Open](captures/revised-mobile-interaction.png) |
| Desktop | [Open](captures/original-desktop.png) | [Open](captures/built-desktop.png) | [Open](captures/revised-desktop.png) |
| Desktop after choice | [Open](captures/original-desktop-interaction.png) | [Open](captures/built-desktop-interaction.png) | [Open](captures/revised-desktop-interaction.png) |

[Hashes, comparison and order](evidence.json) · [Browser checks](../../benchmarks/studio/north_window_gate.py)

The pilot requested Fable 5.2 for planning, Opus 5.5 for implementation and
revision, and Astra 6.3 for review, all at xhigh. Claude Code confirmed
the model and screenshot reads. The Codex route and effort settings are
requests where the CLI provided no confirmation. The comparison is a model
opinion. No visitor study was performed.

One of the original two builds stopped in a macOS subprocess check before
editing. The remaining builder saw both premises and used the other one's
illustrations. The example above compares **two revisions of that one build**.
The delivered patch was applied to a fresh copy. The browser checks replayed
both choices and the switch back using desktop keyboard input at 1280px and
touch emulation at 320, 375 and 768px. The pilot itself had used `git diff --check`
and an assertion on the late choice. The updated workflow fixes the process
check, separates the briefs and runs the full behavior check during generation.

## Run the checks

Use the [source installation](../../README.md#first-run) and activate its
environment. The following test does not call a model.

```sh
cd examples/north-window
python ../../benchmarks/studio/north_window_gate.py
```

## Run a new design comparison

The [automated example](../../benchmarks/studio/north_window.py) invokes the
three native model routes and consumes their usage allowances. Review account
access, local tooling and limits before running. From the repository root, use
a new, disposable Git repository containing only a committed copy of
`initial.html` named `index.html`. The results directory must be new and
outside that repository.

```sh
PYTHONPATH=src python benchmarks/studio/north_window.py --repo /path/to/fixture --out /path/to/results
```

The runner keeps the input checkout unchanged. Read `result.json` and inspect
the generated patch before applying it. Screenshots, timing and model choices
will vary across runs.
