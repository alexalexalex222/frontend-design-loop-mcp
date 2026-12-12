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

It verifies image hashes and labels before review. Claude's judge must show successful
native reads of every supplied screenshot. The judge does not receive the passing
threshold in its prompt. Missing or malformed evidence stays uncertain/error; a
code diff cannot certify rendered UI quality. Already passing designs skip polish,
and unsuccessful or regressing refinements restore the better inspected state.
