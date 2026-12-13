# How much does the guidance change a first pass?

[Inspect the results](../../docs/study/README.md) or open `docs/study/index.html`
locally. These are fictional tasks. No customer work or credentials are needed
to read the results. The [North Window example](../../examples/north-window/README.md)
separately exercises the automated controller.

## What varied

Each of five briefs went to each of four requested model routes three times.
Each attempt received the same working source, desktop and phone input
screenshots, instructions, output format and task-specific acceptance criteria
within its group. All calls requested xhigh. The only deliberate prompt change
was the playbook text.

| Condition | Additional guidance |
| --- | --- |
| Direct | None |
| Prior toolkit | `solve.md` and `creativity.md` from [b0cc9c6](https://github.com/alexalexalex222/frontend-design-loop-mcp/tree/b0cc9c6/src/design_toolkit/playbooks) |
| V2 toolkit | The [same two files in this tree](../../src/design_toolkit/playbooks) |

In all groups the harness asked for a single HTML document and owned the
browser checks. It disabled the automated provider overlays. This isolates
the text available to a host agent on the first pass. The model could read
its inputs and return HTML. It could not iterate in the browser, make its own
files, use the MCP tools mentioned in the playbooks or inspect other attempts.
The optional revision stage in `build.py` is excluded.

The [native routes](../../docs/AUTOMATION.md#native-routes) were Fable 5.2 and
Opus 5.5 through Claude Code, Astra 6.3 through Codex and Gemini 4 Neon through
Antigravity. Claude's successful returns include model and image-read receipts.
Unknown effective settings are recorded as null in the [data](../../docs/study/data.js).
A CLI request does not prove the provider served that model or effort.

## Measurement

1. The primary cutoff was 600 seconds per build. After early timeouts, we
   extended the hard stop to 1,200 seconds on the untouched Fable portfolio,
   queue and essay groups and the Astra queue and essay groups. The secondary
   table includes late returns. The extension was adaptive. Slow routes had
   more chances to finish in that table. Compare the methods within each group.
   Preserve every attempted slot. An incomplete answer earns no browser pass.
2. In Chromium, `check.py` serves each document from an intercepted URL with a
   restrictive content policy. It checks keyboard access by Tab and Enter at
   1280 × 820 and taps at 375 × 812. Each action has an expected text in a
   visible output. The runner checks horizontal overflow, browser errors and
   external requests. [See each exact sequence](cases.py). A second pass
   (`--audit`) checks native controls, live-region markup and an actual text
   change after every step. The additional replay was added during the study
   and applied to every returned document. The source limit is under 30,000 bytes.
3. A separate model reviews the six anonymous **opening images** for a complete
   trio. Opus reviews Astra's groups. Astra reviews the other three routes.
   Presentation order rotates deterministically. The reviewer sees the goal
   and supplied fact paragraph. It does not receive the original source,
   title field, scripted actions, method labels, browser results, timings or
   author names. This led to false flags about names and initial queue states.
   The viewer preserves the original vote with a source check beside the flags. It can select a design, tie or abstain. An unusable response
   earns no preference. Reviewer observations about new claims need manual review.
4. The viewer shows the first changed state separately. The GitHub pages link to
   all captured openings and first actions. The original local PNGs are the
   inputs to review. The viewer uses smaller JPEG reproductions. Generated HTML,
   raw responses, absolute paths and model session logs stay outside the report.

Each cell is a single sample. This is an exploratory comparison with concurrent
requests, different CLI transports, a small number of briefs, incomplete groups
and one machine opinion per complete group. The visual question values clarity
and subject specificity, which the new guidance also encourages. A visual
preference can coexist with a broken interaction, invented copy or excessive
source size. No human preference, time saved, conversion or general model ranking
can be inferred. The interactions cover scripted states only. They cannot certify
the artwork, full accessibility or, for example, the mathematics of a drawing.

## Reproduce locally

Use the [source installation](../../README.md#first-run). Activate that environment
and run from the repository root. The following commands use a POSIX shell.
Always start a new run directory if you change the inputs.

```sh
export PYTHONPATH="$PWD/src"
run="$PWD/out/studio"
mkdir -p "$run/prior"
git archive b0cc9c6 src/design_toolkit/playbooks | tar -xf - -C "$run/prior"
python benchmarks/studio/build.py --root "$run/data" --prepare
python benchmarks/studio/check.py "$run/data"
```

Check all five input results before using a model. These next commands invoke
your configured providers and may incur cost. Review credentials, usage limits
and the complete payload first. Choose a track from `fable`, `opus`, `astra` and
`neon`. This example runs one trio. Omit `--cases shop` to run all five cases.

```sh
python benchmarks/studio/build.py --root "$run/data" --track opus --cases shop \
  --previous "$run/prior/src/design_toolkit/playbooks" --arms direct prior v2
python benchmarks/studio/check.py "$run/data"
python benchmarks/studio/check.py "$run/data" --audit
python benchmarks/studio/blind.py "$run/data"
python benchmarks/studio/report.py "$run/data" "$run/book"
```

For the extended Fable groups use `--cases folio saas story --timeout 1200`.
For Astra use `--cases saas story --timeout 1200` for the extended groups.
A started marker prevents a duplicate attempt. Two consecutive failures stop a
batch for inspection. Re-running the command processes only unattempted slots.
`blind.py` invokes the reviewer for every ready, previously unreviewed trio.
Only run generated code in a suitable isolated environment. Request interception
and a content policy are test precautions and cannot guarantee containment.

## One revision after a missed constraint

[Storefront follow-up](../../docs/study/followup.md)

After the first pass exceeded the requested limit in all three Neon storefronts,
each method received its own measured byte count, minimum required reduction
and original browser results. The guided versions used their own `vision_gate`
and `winner_selection` text. This stage changes the assignment and is reported
separately. It measures a second pass on one case, selected after inspecting the
first results. The reviewer evaluated only the three new openings.

Run the following after the primary storefront builds and browser checks.
This invokes the model for each revision and the reviewer for any ready groups.

```sh
python benchmarks/studio/build.py --root "$run/data" --track neon --cases shop \
  --previous "$run/prior/src/design_toolkit/playbooks" --arms direct prior v2 --stage revise
python benchmarks/studio/check.py "$run/data"
python benchmarks/studio/check.py "$run/data" --audit
python benchmarks/studio/blind.py "$run/data" --stage revise
python benchmarks/studio/followup.py "$run/data" "$run/book"
```

## Enforce a constraint during actual work

If the source must stay under 30,000 bytes, check the physical file. The
[file budget example](file_budget.py) exits 1 at or above the limit and reports
the minimum reduction. Use your own project's limits. Include the check in
your test suite or pass the following options to the toolkit's `run_gates`.

```json
{
  "repo_path": "/absolute/path/to/project",
  "test_command": ["python", "-I", "/absolute/path/to/file_budget.py", "index.html", "--under", "30000"]
}
```

The automated workflow also accepts a `test_command`. Keep existing project
checks enabled, for example by calling the size check in the same test script.
Preserve the best passing checkpoint. Reject a failed revision and inspect the
actual test result before trusting the next design. The example checks one
file's source bytes. Transferred size, requests and load performance require
different measurements.
