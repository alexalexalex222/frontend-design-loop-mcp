# Windows verification

Owning Windows hardware is unnecessary for automated verification. GitHub provides
actual hosted Windows machines. The prepared workflow uses Windows Server 2022
and 2025 with x64 Python 3.10, 3.12 and 3.14, plus Windows 11 on an ARM host with
x64 Python/Node under emulation. The Windows 11 job tests that OS's kernel and
filesystem behavior; it does not establish native ARM64 Python/browser support.

## Release checks

The `portability` job runs the complete test suite, including native Windows
process tests. Platform-specific skipped tests report their reasons. Windows
Job Object tests must execute on Windows rather than being inferred from Mac
mocks. They cover ordinary descendant membership, parent exit, redirected and
held-open pipes, timeout/cancellation, startup failures, inherited stdin/stdout,
and Windows exit status. Source replay checks include physical CRLF bytes, Git
normalization, paths with spaces, and disabled symlinks.

After those tests, the job builds a wheel and source distribution. The portable
release checker installs each into a separate clean environment, without cloud
extras, and runs outside the checkout. It verifies all three console entrypoints,
packaged playbooks, a real `npm` gate and preview, desktop/mobile interactions,
returned PNGs and file hashes, owned preview shutdown, and responsive automated
evaluation through MCP stdio. It invokes no provider or model.

```sh
python -m build --outdir out/distributions
python scripts/verify_installed_package.py --artifact out/distributions --out-dir out/wheel-proof
python scripts/verify_installed_package.py --artifact out/distributions --distribution sdist --installer uv --out-dir out/sdist-proof
```

Git, Node/npm, and Python must be available. Install `uv` for the second route.
The checker installs Chromium in the selected environment; Linux hosts also need
Playwright's documented browser system libraries. Each output directory must be
new or empty. Successful receipts contain the actual OS, Python, installer,
distribution hash and verification result. CI retains the receipts, JUnit test
results, logs, and screenshots, including evidence from failed attempts.

## Current evidence and remaining acceptance

The [October 6 run](https://github.com/alexalexalex222/frontend-design-loop-mcp/actions/runs/37423880131) passed all 19 jobs at commit `6ec1993`.
The portability matrix covered 13 combinations, including Windows 11 on ARM
running x64 Python and Node under emulation. For later revisions, check the
workflow result for the exact commit.

Hosted runners use elevated permissions. Before release, check setup and a
normal workflow in a supported desktop MCP client as a standard Windows user.
Desktop restrictions, local account setup, native ARM64 binaries and live
model inference remain outside the hosted checks.
