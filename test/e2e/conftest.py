from __future__ import annotations

from pathlib import Path
from test.helpers import run_tool
from test.samples import MODULE_LEVEL_TESTS, NAMESPACE_WITH_ONE_METHOD

import pytest


@pytest.fixture
def default_output(tmp_path: Path) -> str:
    path = tmp_path / "test_output.py"
    path.write_text(NAMESPACE_WITH_ONE_METHOD)
    return run_tool(str(path)).stdout.strip()


@pytest.fixture
def verbose_output(tmp_path: Path) -> str:
    path = tmp_path / "test_example.py"
    path.write_text(MODULE_LEVEL_TESTS)
    return run_tool(str(path), "--verbose").stdout
