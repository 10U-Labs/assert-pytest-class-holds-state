from __future__ import annotations

import ast
import subprocess
import sys


def parse_class(code: str) -> ast.ClassDef:
    node = ast.parse(code).body[0]
    if not isinstance(node, ast.ClassDef):
        raise TypeError(node)
    return node


def run_tool(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", "assert_pytest_class_holds_state", *args],
        capture_output=True,
        text=True,
        check=False,
    )
