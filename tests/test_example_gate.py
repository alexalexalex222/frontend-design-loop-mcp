"""The size checker must block a visually appealing but over-budget deliverable."""

import sys
from pathlib import Path

import pytest

from design_toolkit.server import run_gates


@pytest.mark.parametrize("size,passes", [(29_999, True), (30_000, False), (30_001, False)])
async def test_size_gate_uses_physical_bytes_and_exclusive_bound(tmp_path, size, passes):
    script = Path(__file__).resolve().parents[1] / "benchmarks/studio/file_budget.py"
    name = "fixture with spaces.html"
    (tmp_path / name).write_bytes("€".encode() + b"x" * (size - 3))
    result = await run_gates(
        repo_path=str(tmp_path),
        test_command=[sys.executable, "-I", str(script), name, "--under", "30000"],
    )
    assert result["test_ok"] is passes
    assert result["test_return_code"] == (0 if passes else 1)
    assert f"{size:,} bytes" in result["test_stdout"]
