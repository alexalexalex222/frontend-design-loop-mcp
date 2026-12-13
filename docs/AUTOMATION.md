# Automated edits and visual review

Follow [the source installation guide](../README.md#first-run) first. The examples
use macOS/Linux paths. On Windows, replace `.venv/bin/` with `.venv\Scripts\`
and use the corresponding `.exe` command.

For the automated loop, add `--workflow automated` to any setup print/install flag:

```sh
.venv/bin/frontend-design-loop-setup --workflow automated --print-codex-config
```

Select provider, model, effort, and authentication policy explicitly in the tool
call/configuration using settings supported by your installed CLI. Native CLI flow
uses an existing CLI login. Supported native routes work without an API key.
Setup never changes login state or your default provider/model. Cloud adapters
are optional. Install them from source with `.venv/bin/python -m pip install ".[cloud]"`. The automated server offers
`frontend_design_loop_design`, `frontend_design_loop_eval`, and
`frontend_design_loop_solve`; inspect their tool schemas for current options.

A native automated call can use different models for editing and review:

```json
{
  "repo_path": "/absolute/path/to/site",
  "goal": "Improve the booking page for first-time customers while preserving its working submission flow.",
  "provider": "codex_cli",
  "model": "gpt-6.2-sol",
  "builder_effort": "high",
  "vision_provider": "claude_cli",
  "vision_model": "claude-opus-5-5",
  "judge_effort": "high",
  "auth_mode": "subscription",
  "preview_command": ["npm", "run", "dev", "--", "--port", "{port}"],
  "preview_url": "http://127.0.0.1:{port}",
  "worktree_setup_command": ["npm", "ci", "--ignore-scripts"],
  "design_scope": "refine"
}
```

Pass that payload to `frontend_design_loop_design`. Choose model identifiers and
exact effort levels advertised by your installed CLI and available to your account;
these examples are not an entitlement guarantee. Configure `refiner_provider`,
`refiner_model`, and `refiner_effort` independently when needed. No hidden model or
provider fallback occurs. Subscription mode supports native Codex, first-party
Claude Code, and verified native OpenAI OAuth routes in OpenCode. API or other CLI
adapters require explicit `auth_mode="configured"` and optional dependencies.

Automation edits directly in disposable Git worktrees by default. Set
`editing_mode="patch"` for structured patches, supplying `context_files` or automatic
context selection. It snapshots retained dirty working contents without changing your
index, captures a comparable baseline, and verifies that delivered changes reproduce
the chosen candidate. `worktree_setup_command` installs dependencies inside each
isolated worktree; use the project's actual command. Optional `worktree_reuse_dirs`
shares directories through symlinks and is an explicit tradeoff rather than a default.
Ignored files, generated untracked outputs, and sensitive untracked names are excluded
and recorded. Ignored environment files are not copied into worktrees. Secrets
embedded in ordinary source are outside this name-based policy.

For clients with short call deadlines, use `frontend_design_loop_start` with
`repo_path`, `goal`, and a `settings` object containing the design options above
(excluding repo_path/goal), then poll `frontend_design_loop_status` or cancel with
`frontend_design_loop_cancel`. Jobs last for the running server's lifetime.
Native execution records distinguish requested settings, runtime observations, and
unsupported controls. An effective model/effort remains unknown when the CLI does
not provide a receipt; native temperature/token caps are not pretended to work.

The optional toolkit reviewer takes the `manifest_path` returned by capture:

```text
review_design(manifest_path="<candidate manifest>", baseline_manifest_path="<baseline manifest>",
              goal="<audience and task>", provider="claude_cli", model="claude-opus-5-5", effort="high")
```

A review verifies image hashes and labels. With a baseline, a model must describe
a concrete improvement for the user and point to corresponding screenshots. Claude
Code must also report successful native reads of every supplied image. Browser
failures block acceptance. An absolute score can never certify improvement by itself.

For two alternatives that have already passed their checks, use the toolkit's
optional comparison. Supply the same viewport labels and scripted states.

```text
compare_designs(first_manifest_path="<first manifest>", second_manifest_path="<second manifest>",
                goal="Find the total before adding a pair to the bag on a phone.",
                provider="codex_cli", model="gpt-6.3-astra", effort="xhigh")
```

The reviewer sees both sets of pixels in content-based order without file paths,
candidate numbers, scores or model names. The caller gets the mapping, arguments
for both options and a choice of first, second, tie or uncertain. Identical captures
tie without a model call. Failed browser checks block the comparison. A review
cannot verify the source revision or whether people prefer the design.

## Direct a redesign

In the payload above, set `design_scope` to `redesign`. Include the audience, the
decision that matters and any facts, behaviors or qualities the result must protect.
For example, to exercise a local product configurator, include the following
options. Replace selectors and assertions with those of the actual site.

```json
{
  "design_scope": "redesign",
  "goal": "Help a buyer picture the glaze and see the exact price for a pair before committing. Keep both prices, all existing copy and local bag behavior.",
  "planner_provider": "claude_cli",
  "planner_model": "claude-fable-5-2",
  "planner_effort": "xhigh",
  "interaction_steps": [
    {"action": "click", "selector": "#kelp"},
    {"action": "expect_text", "selector": "#result", "value": "Kelp · $54"},
    {"action": "click", "selector": "#add"},
    {"action": "expect_text", "selector": "#result", "value": "In bag · Kelp · $54"}
  ],
  "native_edit_timeout_s": 1200,
  "apply_to_repo": false
}
```

The visual planner sees the source context, original screenshots and goal. Each
builder has a distinct assignment in its own worktree. Use `candidate_directions`
to supply your own premises. The runner compares each build against the same
original. It can challenge a passing redesign once when the review suggests a
specific experiment. A challenger must pass and beat the previous qualified
checkpoint in a separate comparison. A failed or tied challenger loses its changes.

Look at `decision.json`, the chosen patch, the candidate reports and their actual
screenshots. If multiple alternatives qualify, an anonymous comparison chooses
between them. A tie keeps the incumbent. Uncertainty in a final comparison leaves
the choice pending. Skipped tests remain unverified. See the
[upgrade guide](UPGRADE_INTERFACES.md#calls-and-defaults) for call counts.

## Native routes

These are example request values used in the study. Verify access locally.
Service limits and billing depend on the selected account.

| Provider | Model | Effort requested | Transport |
| --- | --- | --- | --- |
| `claude_cli` | `claude-fable-5-2`, `claude-opus-5-5` | `xhigh` | Claude Code, native edits or patches |
| `codex_cli` | `gpt-6.3-astra` | `xhigh` | Codex, native edits or patches |
| `agy_cli` | `gemini-4-neon-xhigh` | `xhigh` | Antigravity, completions and visual review, patch mode for edits |

For Antigravity use `auth_mode="configured"`. The adapter checks the installed
model list and effort, uses a temporary task directory and requests sandboxing.
It does not verify the login type, isolate all user configuration or attest each
image read. Use only inputs cleared for that account, including context, paths,
screenshots and any inherited instructions. The automated workflow shares one
auth policy across roles. A configured workflow permits configured credentials
for all roles. Use separate toolkit calls if you need separate policies.
Check execution records for which settings were confirmed. A requested setting
with no receipt stays unknown.
