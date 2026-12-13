# Frontend Design Loop MCP

<!-- mcp-name: io.github.alexalexalex222/frontend-design-loop-mcp -->

Let a coding agent try different designs in a real browser, check the task a
visitor came to do and show you exactly what improved. Keep your existing
agent in charge or run an automated comparison in isolated Git worktrees.

### Can a first-time stargazer tell when to arrive?

[North Window](examples/north-window/README.md) starts with a working text-only
invitation. A visitor can choose the Moon or a double star. The start time
and arrival time differ by ten minutes. The design has to make both choices
clear on a phone.

![Phone captures showing the original, a first design and the selected revision with a highlighted arrival time.](examples/north-window/decision.png)

Both initial designs and their revisions scored **8/10**. One revision made
the arrival time easier to distinguish. The other rendered 380 pixels wide on
a 375-pixel phone. The loop kept the first revision and rolled the second back.
Replaying the patches also exposed a screenshot taken during a transition.
[See the evidence and try both finalists](examples/north-window/README.md).

### Do the prompts help?

[Choose between the results](docs/study/README.md) for a storefront, print
portfolio, incident queue, field essay and wave mixer. Each brief went to four
model routes, with three versions of the instructions. The comparison includes
direct wins, failures and missed constraints. Open `docs/study/index.html` from
the clone for a blind viewer with phone, desktop and after-action images.
No install or model account is needed to view the evidence.

Within ten minutes, six of the twenty groups returned all three pages.
The visual reviewers preferred V2 four times and the direct prompt twice.
**All four V2 preferences exceeded the source-size limit.** Across twenty
attempts per method, four V2 pages, five prior-toolkit pages and three direct
pages met both the browser checks and the size limit within that time.
Including late returns, 38 of 60 attempts produced a page and 22 timed out.
Across ten complete groups, V2 earned five preferences, direct prompting four
and the prior toolkit one. The [results](docs/study/README.md) and
[storefront follow-up](docs/study/followup.md) show why visual preference
and meeting the brief need separate checks.

This [study](benchmarks/studio/README.md) isolates the first-pass playbook text.
North Window exercises the automated planner, editor, reviewer and patch delivery.

## First run

**Install the 2.0.0 source tree from GitHub.** Check the
[package index](https://pypi.org/project/frontend-design-loop-mcp/) separately for published versions.
Use Git and Python 3.10 or newer. Setup downloads Playwright Chromium if
needed. The steps below leave client settings alone and make no model calls.

### macOS and Linux

```sh
git clone https://github.com/alexalexalex222/frontend-design-loop-mcp.git
cd frontend-design-loop-mcp
python3 -m venv .venv
.venv/bin/python -m pip install .
.venv/bin/frontend-design-loop-setup
.venv/bin/frontend-design-loop-setup --doctor --smoke
.venv/bin/python scripts/demo.py
```

### Windows PowerShell

Use `py -3` in place of `python` if that is your launcher.

```powershell
git clone https://github.com/alexalexalex222/frontend-design-loop-mcp.git
cd frontend-design-loop-mcp
python -m venv .venv
.venv\Scripts\python.exe -m pip install .
.venv\Scripts\frontend-design-loop-setup.exe
.venv\Scripts\frontend-design-loop-setup.exe --doctor --smoke
.venv\Scripts\python.exe scripts\demo.py
```

If Linux needs additional browser libraries, see [troubleshooting](docs/TROUBLESHOOTING.md).
After pulling new code, rerun the install step in the same environment.

### What you should see

```text
Before mobile   failed
Before desktop  passed
After  mobile   passed
After  desktop  passed
PASS: reproduced the phone-only failure and verified the one-line fix.
```

This quick check tests the browser harness. Open the local report URL printed at the end. Each run gets its own folder in
`out/demo/`. You can open the full-size images and the JSON checks for each page.

The [fictional workshop page](examples/press/index.html) ignores clicks below
500 pixels. The demo removes that line in a temporary copy, verifies both pages
at 375 and 1200 pixels, and stops the preview. The expected initial failure is
part of the test. Any other outcome should make the command exit nonzero.

## Connect a coding agent

Use the same virtual environment to print the configuration for your MCP client.

| Platform | Generic JSON | Codex TOML |
| --- | --- | --- |
| macOS / Linux | `.venv/bin/frontend-design-loop-setup --print-config` | `.venv/bin/frontend-design-loop-setup --print-codex-config` |
| Windows | `.venv\Scripts\frontend-design-loop-setup.exe --print-config` | `.venv\Scripts\frontend-design-loop-setup.exe --print-codex-config` |

Merge the entry into your [client configuration](docs/FRONTEND_DESIGN_LOOP_MCP.md)
and restart the client. Keep the virtual environment in place. The absolute
Python path lets the client start the server even when its PATH differs from
your shell. Only use an explicit `--install-*` option if you want setup to
write client settings.

For a redesign, give the agent a real decision to improve. For example, in a
shop with two glazes and a local bag, try the following request.

> Read the solve playbook. A buyer choosing between glazes needs to see the pair
> total before adding it to their bag. Capture the current flow on a phone and
> desktop. Try two different ways to make that choice easier. Preserve prices,
> product details and the existing bag logic. Test switching finishes, adding
> each to the bag and changing your mind. Show the strongest reason to keep the
> original, what changed after the click and the version you would ship.

For a focused repair, use a project with a local preview and an interactive menu.

> Read the solve playbook. Start the preview and show me the menu on a phone
> and a desktop before editing. Open the menu at both widths and verify a link
> becomes visible. If either check fails, fix it and repeat both checks. Show
> me the before and after images, then stop the preview.

### Choose a workflow

Already using 1.0.0? [Keep your existing tools or run both servers](docs/UPGRADE_INTERFACES.md).

| | Toolkit (default) | Automated loop (opt-in) |
| --- | --- | --- |
| Who edits | The agent already running in your client | A provider you select, working in isolated Git worktrees |
| What you need | A local stdio MCP client with image support for visual inspection | Git and a configured provider for generation |
| Model use | Only explicit `review_design` and `compare_designs` calls launch a separate reviewer | Design and solve call models. By default, evaluation returns screenshots for your client to judge. |

The toolkit exposes `get_playbook`, `build_context`, `run_gates`,
`preview_start`, `capture_screenshots`, `preview_stop`, `review_design` and `compare_designs`.
For automated edits, add `--workflow automated` to a configuration command.
Set `design_scope` to `repair`, `refine` (default) or `redesign`. Redesigns
default to a visual plan and two builds. Review the
[model call budget](docs/UPGRADE_INTERFACES.md#calls-and-defaults) before running.
See [automated edits and review](docs/AUTOMATION.md) for the tool calls,
model selection, background jobs, patch verification and recovery limits.

## What a passing check means

- A click proves the browser executed an action. Use `expect_visible` or
  `expect_text` to establish the result.
- Each capture records the viewport, interaction steps, PNG hashes, console
  errors, overflow and resource checks. Skipped tests stay unverified. Missing
  evidence or an uncertain capture needs inspection.
- Compare the same task and viewport before and after. Screenshots alone cannot
  prove design quality, accessibility or user preference.

Preview and test commands run with your local permissions. Use trusted projects.
The browser can load external assets by default. Choose `asset_policy="same_origin"`
for a self-contained page. Inspect screenshots, logs and code before sharing them.

## Windows and compatibility

Thanks to [Pandozer’s report and patch](https://github.com/alexalexalex222/frontend-design-loop-mcp/issues/1),
1.1.0 addresses checkout paths with spaces, child processes reading from the
MCP connection, and preview processes that survived shutdown.

The historical [October 6 checks](https://github.com/alexalexalex222/frontend-design-loop-mcp/actions/runs/37423880131)
passed on commit `6ec1993` across Linux, macOS and Windows. Windows 11 used
x64 tools on ARM under emulation. A standard-user Windows desktop client remains
unverified. See [Windows verification](docs/WINDOWS_VERIFICATION.md) and
[current CI](https://github.com/alexalexalex222/frontend-design-loop-mcp/actions/workflows/ci.yml).

[Changelog](CHANGELOG.md) · [Contributing](CONTRIBUTING.md) · [Prior design examples](docs/GALLERY.md) · [Registry metadata](server.json) · [MIT license](LICENSE)
