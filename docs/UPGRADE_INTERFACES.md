# Moving from 1.0.0 to the 2.0.0 source tree

If your client already calls `frontend_design_loop_eval`, keep the automated
server. If your agent makes its own edits and wants to inspect the result, use
the toolkit. You can register both under their distinct names.

| Setup selection | Default server name | Python module |
| --- | --- | --- |
| Default | `frontend-design-toolkit` | `design_toolkit.server` |
| `--workflow automated` | `frontend-design-loop-mcp` | `frontend_design_loop_mcp.mcp_server` |

1. Install from the [checkout](../README.md#first-run) in a separate environment.
   Leave your existing installation in place until the new one works.
2. Print both configurations if you need both workflows. On macOS and Linux, run
   `.venv/bin/frontend-design-loop-setup --print-config` and
   `.venv/bin/frontend-design-loop-setup --workflow automated --print-config`.
   On Windows, use `.venv\Scripts\frontend-design-loop-setup.exe`.
3. Merge the desired entries into the existing client configuration. Preserve
   other servers. If you previously disabled an entry, check that setting before
   expecting tools to appear. Restart the client.
4. For the toolkit, try `get_playbook(name="solve")` and run the
   [local demo](../README.md#what-you-should-see). For the automated server,
   check that `frontend_design_loop_eval` appears in the client’s tool list.

The toolkit can return labeled PNG images and a JSON manifest. Select a client
that supports image content for visual inspection. The optional `review_design`
and `compare_designs` calls invoke the selected provider. Native CLI adapters can load without the
optional cloud dependencies. Install the cloud extra only for a workflow that
needs it.

For a rollback, restore your previous client entry and restart the client.
No migration of project files or accounts is required.

## Calls and defaults

The default toolkit runs no extra model on capture. Its playbooks guide the host.
The opt-in automated `frontend_design_loop_design` has the following defaults
when you supply no planner or directions.

| Scope | Visual plan | Builds | Visual revision budget per build |
| --- | --- | --- | --- |
| `repair` | Off | 1 | 1 |
| `refine` (default) | Off | 1 | 1 |
| `redesign` | On | 2 | 2 |

A clean redesign with two qualifying builds and no challenges typically uses
six model calls. There is one plan, two builds, two reviews and a final comparison.
A visual revision adds an edit and a review, plus a comparison when both states
qualify. Test fixes, optional section reviews and other planning modes can add
calls. Budget each role on the selected account. A native edit can itself use many
model turns. `native_edit_timeout_s` defaults to 600 per native editor invocation.

To limit a redesign to one build and one review, explicitly set
`planning_mode="off"`, `max_candidates=1`, `max_fix_rounds=0`,
`max_vision_fix_rounds=0` and leave section creativity off. Keep baseline capture
enabled for a comparative decision. Disabling it only permits an absolute assessment.

## Review clients upgrading from 1.1

The design wrapper uses a default score threshold of 8.0. A passing score alone
cannot beat a baseline. Review providers that return `baseline_comparison="better"`
must include `gain` with integer `candidate_image` and `baseline_image` indices from
the supplied manifest and nonempty `change` and `effect` descriptions. Use
`next_experiment` for one testable improvement, or an empty string to stop.
Treat `winner=null` as a normal outcome. Inspect the decision, blockers and
gate receipts before applying changes. A tied final comparison returns
`tie_default` and the index of the incumbent. When the lower-level solve tool
allows a nonpassing fallback it returns `best_effort`. The design wrapper
disables that fallback. Update strict toolkit allowlists if you
want to call `compare_designs`.
