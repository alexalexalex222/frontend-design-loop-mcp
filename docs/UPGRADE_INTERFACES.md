# Moving from 1.0.0 to the 1.1.0 source tree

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
that supports image content for visual inspection. An explicit `review_design`
call invokes the selected provider. Native CLI adapters can load without the
optional cloud dependencies. Install the cloud extra only for a workflow that
needs it.

For a rollback, restore your previous client entry and restart the client.
No migration of project files or accounts is required.
