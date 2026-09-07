from __future__ import annotations

from pathlib import Path
from test.helpers import run_tool
from test.samples import (
    ASYNC_NAMESPACE,
    DECORATED_CLASS,
    EMPTY_NAMESPACE,
    FACTORY_SUITE,
    FIXTURE_HOLDER,
    HELPER_HOLDER,
    INHERITANCE_STUB,
    MODULE_LEVEL_TESTS,
    NAMESPACE,
    NON_TEST_CLASS,
    TWO_NAMESPACES,
)

import pytest


@pytest.mark.e2e
class TestCliExitCodes:
    def test_exit_0_when_tests_live_at_module_level(
        self, tmp_path: Path
    ) -> None:
        path = tmp_path / "test_clean.py"
        path.write_text(MODULE_LEVEL_TESTS)
        assert run_tool(str(path)).returncode == 0

    def test_exit_1_when_a_class_holds_only_tests(
        self, tmp_path: Path
    ) -> None:
        path = tmp_path / "test_namespace.py"
        path.write_text(NAMESPACE)
        assert run_tool(str(path)).returncode == 1

    def test_exit_1_when_a_class_holds_nothing_at_all(
        self, tmp_path: Path
    ) -> None:
        path = tmp_path / "test_empty.py"
        path.write_text(EMPTY_NAMESPACE)
        assert run_tool(str(path)).returncode == 1

    def test_exit_2_when_file_not_found(self) -> None:
        assert run_tool("nonexistent_file.py").returncode == 2

    def test_missing_file_is_reported(self) -> None:
        assert "not found" in run_tool("nonexistent_file.py").stderr.lower()

    def test_exit_2_when_syntax_error(self, tmp_path: Path) -> None:
        path = tmp_path / "test_broken.py"
        path.write_text("class TestBroken( invalid syntax")
        assert run_tool(str(path)).returncode == 2


@pytest.mark.e2e
class TestOutputFormat:
    def test_default_output_names_the_file(self, default_output: str) -> None:
        assert "test_output.py" in default_output

    def test_default_output_names_the_line(self, default_output: str) -> None:
        assert ":2:" in default_output

    def test_default_output_names_the_class(self, default_output: str) -> None:
        assert "TestThing" in default_output

    def test_default_output_ends_with_the_reason(
        self, default_output: str
    ) -> None:
        assert default_output.endswith("belong at module level")

    def test_count_mode_outputs_only_count(self, tmp_path: Path) -> None:
        path = tmp_path / "test_example.py"
        path.write_text(TWO_NAMESPACES)
        assert run_tool(str(path), "--count").stdout.strip() == "2"

    def test_quiet_mode_produces_no_output(self, tmp_path: Path) -> None:
        path = tmp_path / "test_example.py"
        path.write_text(NAMESPACE)
        assert run_tool(str(path), "--quiet").stdout == ""

    def test_quiet_mode_still_exits_1(self, tmp_path: Path) -> None:
        path = tmp_path / "test_example.py"
        path.write_text(NAMESPACE)
        assert run_tool(str(path), "--quiet").returncode == 1

    def test_verbose_mode_shows_scanning(self, verbose_output: str) -> None:
        assert "Scanning" in verbose_output

    def test_verbose_mode_shows_files_scanned(
        self, verbose_output: str
    ) -> None:
        assert "Files scanned:" in verbose_output

    def test_verbose_mode_shows_findings(self, verbose_output: str) -> None:
        assert "Findings:" in verbose_output


@pytest.mark.e2e
class TestFileDiscovery:
    def test_scans_directory_recursively(self, tmp_path: Path) -> None:
        subdir = tmp_path / "subdir"
        subdir.mkdir()
        (tmp_path / "test_root.py").write_text(NAMESPACE)
        (subdir / "test_nested.py").write_text(NAMESPACE)
        assert run_tool(str(tmp_path), "--count").stdout.strip() == "2"

    def test_only_scans_test_files(self, tmp_path: Path) -> None:
        (tmp_path / "test_valid.py").write_text(NAMESPACE)
        (tmp_path / "helpers.py").write_text(NAMESPACE)
        (tmp_path / "conftest.py").write_text(NAMESPACE)
        assert run_tool(str(tmp_path), "--count").stdout.strip() == "1"

    def test_exclude_patterns(self, tmp_path: Path) -> None:
        (tmp_path / "test_include.py").write_text(NAMESPACE)
        (tmp_path / "test_exclude.py").write_text(NAMESPACE)
        result = run_tool(
            str(tmp_path), "--exclude", "**/test_exclude.py", "--count"
        )
        assert result.stdout.strip() == "1"

    def test_glob_patterns(self, tmp_path: Path) -> None:
        subdir = tmp_path / "suite"
        subdir.mkdir()
        (subdir / "test_a.py").write_text(NAMESPACE)
        (subdir / "test_b.py").write_text(NAMESPACE)
        result = run_tool(f"{tmp_path}/suite/test_*.py", "--count")
        assert result.stdout.strip() == "2"

    def test_skips_hidden_directories(self, tmp_path: Path) -> None:
        hidden_dir = tmp_path / ".hidden"
        hidden_dir.mkdir()
        (tmp_path / "test_visible.py").write_text(NAMESPACE)
        (hidden_dir / "test_hidden.py").write_text(NAMESPACE)
        assert run_tool(str(tmp_path), "--count").stdout.strip() == "1"


@pytest.mark.e2e
class TestBehaviorFlags:
    def test_fail_fast_reports_one_finding(self, tmp_path: Path) -> None:
        (tmp_path / "test_a.py").write_text(NAMESPACE)
        (tmp_path / "test_b.py").write_text(NAMESPACE)
        stdout = run_tool(str(tmp_path), "--fail-fast").stdout
        assert len([ln for ln in stdout.strip().split("\n") if ln]) == 1

    def test_fail_fast_exits_1(self, tmp_path: Path) -> None:
        (tmp_path / "test_a.py").write_text(NAMESPACE)
        (tmp_path / "test_b.py").write_text(NAMESPACE)
        assert run_tool(str(tmp_path), "--fail-fast").returncode == 1

    def test_warn_only_always_exits_0(self, tmp_path: Path) -> None:
        path = tmp_path / "test_namespace.py"
        path.write_text(NAMESPACE)
        assert run_tool(str(path), "--warn-only").returncode == 0


@pytest.mark.e2e
class TestWhatAClassMayHold:
    def test_a_base_is_enough(self, tmp_path: Path) -> None:
        path = tmp_path / "test_stub.py"
        path.write_text(INHERITANCE_STUB)
        assert run_tool(str(path)).returncode == 0

    def test_a_decorator_is_enough(self, tmp_path: Path) -> None:
        path = tmp_path / "test_marked.py"
        path.write_text(DECORATED_CLASS)
        assert run_tool(str(path)).returncode == 0

    def test_a_fixture_is_enough(self, tmp_path: Path) -> None:
        path = tmp_path / "test_fixture.py"
        path.write_text(FIXTURE_HOLDER)
        assert run_tool(str(path)).returncode == 0

    def test_a_helper_is_enough(self, tmp_path: Path) -> None:
        path = tmp_path / "test_helper.py"
        path.write_text(HELPER_HOLDER)
        assert run_tool(str(path)).returncode == 0

    def test_an_async_namespace_is_still_a_namespace(
        self, tmp_path: Path
    ) -> None:
        path = tmp_path / "test_async.py"
        path.write_text(ASYNC_NAMESPACE)
        assert run_tool(str(path)).returncode == 1

    def test_a_class_named_otherwise_is_ignored(self, tmp_path: Path) -> None:
        path = tmp_path / "test_other.py"
        path.write_text(NON_TEST_CLASS)
        assert run_tool(str(path)).returncode == 0

    def test_a_suite_a_function_produces_is_ignored(
        self, tmp_path: Path
    ) -> None:
        path = tmp_path / "test_factory.py"
        path.write_text(FACTORY_SUITE)
        assert run_tool(str(path)).returncode == 0


@pytest.mark.e2e
class TestEdgeCases:
    def test_empty_test_file(self, tmp_path: Path) -> None:
        path = tmp_path / "test_empty_file.py"
        path.write_text("")
        assert run_tool(str(path)).returncode == 0

    def test_multiple_files_with_mixed_results(self, tmp_path: Path) -> None:
        (tmp_path / "test_clean.py").write_text(MODULE_LEVEL_TESTS)
        (tmp_path / "test_held.py").write_text(FIXTURE_HOLDER)
        (tmp_path / "test_loose.py").write_text(NAMESPACE)
        assert run_tool(str(tmp_path), "--count").stdout.strip() == "1"

    def test_reports_correct_line_numbers(self, tmp_path: Path) -> None:
        path = tmp_path / "test_lines.py"
        path.write_text(
            "x = 1\ny = 2\nclass TestOnLine3:\n    def test_a(self):\n"
            "        assert True\n"
        )
        assert ":3:" in run_tool(str(path)).stdout

    def test_deduplicates_files(self, tmp_path: Path) -> None:
        path = tmp_path / "test_dupe.py"
        path.write_text(NAMESPACE)
        result = run_tool(str(path), str(path), "--count")
        assert result.stdout.strip() == "1"
