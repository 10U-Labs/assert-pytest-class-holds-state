from __future__ import annotations

import ast
import os
from dataclasses import dataclass

MESSAGE = "the test methods belong at module level"

FUNCTIONS = (ast.FunctionDef, ast.AsyncFunctionDef)
ASSIGNMENTS = (ast.Assign, ast.AnnAssign, ast.AugAssign)


@dataclass(frozen=True)
class Finding:
    path: str
    line_number: int
    class_name: str

    def __str__(self) -> str:
        return f"{self.path}:{self.line_number}:{self.class_name}: {MESSAGE}"


def is_test_class(name: str) -> bool:
    return name.startswith("Test")


def is_test_file(path: str) -> bool:
    basename = os.path.basename(path)
    return basename.startswith("test_") or basename.endswith("_test.py")


def _is_fixture(decorator: ast.expr) -> bool:
    node = decorator.func if isinstance(decorator, ast.Call) else decorator
    if isinstance(node, ast.Attribute):
        return node.attr == "fixture"
    return isinstance(node, ast.Name) and node.id == "fixture"


def _is_test_method(node: ast.FunctionDef | ast.AsyncFunctionDef) -> bool:
    if any(_is_fixture(decorator) for decorator in node.decorator_list):
        return False
    return node.name.startswith("test")


def _holds_an_assignment(node: ast.ClassDef) -> bool:
    return any(isinstance(stmt, ASSIGNMENTS) for stmt in node.body)


def _holds_a_helper(node: ast.ClassDef) -> bool:
    return any(
        not _is_test_method(stmt)
        for stmt in node.body
        if isinstance(stmt, FUNCTIONS)
    )


def holds_state(node: ast.ClassDef) -> bool:
    return bool(
        node.bases
        or node.keywords
        or node.decorator_list
        or _holds_an_assignment(node)
        or _holds_a_helper(node)
    )


class NamespaceFinder(ast.NodeVisitor):
    def __init__(self, path: str) -> None:
        self.path = path
        self.findings: list[Finding] = []

    def generic_visit(self, node: ast.AST) -> None:
        if isinstance(node, FUNCTIONS):
            return
        if isinstance(node, ast.ClassDef):
            self._check_class(node)
        super().generic_visit(node)

    def _check_class(self, node: ast.ClassDef) -> None:
        if is_test_class(node.name) and not holds_state(node):
            self.findings.append(Finding(self.path, node.lineno, node.name))


def scan_file(path: str, content: str) -> list[Finding]:
    tree = ast.parse(content, filename=path)
    finder = NamespaceFinder(path)
    finder.visit(tree)
    return finder.findings
