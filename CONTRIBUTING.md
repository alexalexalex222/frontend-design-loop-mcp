# Contributing

## Product boundary

Frontend Design Loop MCP is the public MCP product surface.
Keep this repo focused on starting, fixing, improving, and verifying frontend work for coding agents.

## Default workflow

Follow the [first run](README.md#first-run) and install development dependencies
with `.venv/bin/python -m pip install '.[dev]'`. The toolkit is the default
server. Start with `get_playbook(name="solve")`. Use `--workflow automated` for
the separate server that exposes `frontend_design_loop_eval`.

On macOS or Linux, `./scripts/setup.sh` prepares a local environment and runs
the toolkit checks. It leaves client settings alone unless you explicitly pass
`--install-all-detected-clients`. For a single client, prefer the setup CLI’s
specific install option or copy the printed configuration.

## Verification

Run before shipping changes:

```bash
PYTHONPATH=src .venv/bin/python -m pytest -q --import-mode=importlib
PYTHONPATH=src .venv/bin/python scripts/preflight_check.py
PYTHONPATH=src .venv/bin/python scripts/smoke_mcp_stdio.py --preview
PYTHONPATH=src .venv/bin/python scripts/demo.py
```

## Local install note

`./scripts/setup.sh` uses a non-editable install on purpose so the generated
console scripts work reliably on the current Python 3.14 toolchain. For source
tests and local iteration, keep using `PYTHONPATH=src` commands.
