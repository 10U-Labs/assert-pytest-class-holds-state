from __future__ import annotations

import importlib
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path
from test.samples import (
    ANNOTATED_ATTRIBUTE,
    ASYNC_FACTORY_SUITE,
    ASYNC_NAMESPACE,
    AUTOUSE_FIXTURE_HOLDER,
    BARE_FIXTURE_HOLDER,
    CALLED_FIXTURE_HOLDER,
    CLASS_ATTRIBUTE,
    DECLARED_ATTRIBUTE,
    DECORATED_CLASS,
    EMPTY_NAMESPACE,
    FACTORY_SUITE,
    FIXTURE_HOLDER,
    FIXTURE_NAMED_LIKE_A_TEST,
    HELPER_HOLDER,
    INHERITANCE_STUB,
    INHERITANCE_STUB_WITH_METHOD,
    KEYWORD_BASE,
    MODULE_LEVEL_TESTS,
    NAMESPACE,
    NAMESPACE_INSIDE_A_NAMESPACE,
    NAMESPACE_WITH_DOCSTRING,
    NAMESPACE_WITH_ONE_METHOD,
    NON_TEST_CLASS,
    PARAMETRIZED_TESTS,
    PLAIN_HELPER_HOLDER,
    SETUP_METHOD_HOLDER,
    SUBSCRIPT_DECORATED_TESTS,
    TWO_NAMESPACES,
)
from unittest.mock import patch

import pytest

RunCli = Callable[[list[str]], tuple[int, str, str]]
MakeFile = Callable[[str, str], Path]


@pytest.mark.integration
class TestCliExitCodes:
    def test_exit_0_no_findings(
        self, run_cli: RunCli, test_file: MakeFile
    ) -> None:
        path = test_file(MODULE_LEVEL_TESTS, "test_clean.py")
        assert run_cli([str(path)])[0] == 0

    def test_exit_1_with_findings(
        self, run_cli: RunCli, test_file: MakeFile
    ) -> None:
        path = test_file(NAMESPACE, "test_namespace.py")
        assert run_cli([str(path)])[0] == 1

    def test_exit_2_missing_file(self, run_cli: RunCli) -> None:
        assert run_cli(["nonexistent.py"])[0] == 2

    def test_missing_file_is_reported(self, run_cli: RunCli) -> None:
        assert "not found" in run_cli(["nonexistent.py"])[2].lower()

    def test_warn_only_always_exit_0(
        self, run_cli: RunCli, test_file: MakeFile
    ) -> None:
        path = test_file(NAMESPACE, "test_namespace.py")
        assert run_cli([str(path), "--warn-only"])[0] == 0


@pytest.mark.integration
class TestCliOutput:
    def test_default_output_is_one_line(self, default_output: str) -> None:
        assert len(default_output.split("\n")) == 1

    def test_default_output_starts_with_path(
        self, default_output_parts: list[str]
    ) -> None:
        assert "test_example.py" in default_output_parts[0]

    def test_default_output_reports_the_line(
        self, default_output_parts: list[str]
    ) -> None:
        assert default_output_parts[1] == "2"

    def test_default_output_names_the_class(
        self, default_output_parts: list[str]
    ) -> None:
        assert default_output_parts[2] == "TestThing"

    def test_default_output_explains_the_finding(
        self, default_output: str
    ) -> None:
        assert default_output.endswith("belong at module level")

    def test_count_output(self, run_cli: RunCli, test_file: MakeFile) -> None:
        path = test_file(TWO_NAMESPACES, "test_example.py")
        assert run_cli([str(path), "--count"])[1].strip() == "2"

    def test_quiet_no_output(
        self, run_cli: RunCli, test_file: MakeFile
    ) -> None:
        path = test_file(NAMESPACE, "test_example.py")
        assert run_cli([str(path), "--quiet"])[1] == ""

    def test_quiet_still_exits_1(
        self, run_cli: RunCli, test_file: MakeFile
    ) -> None:
        path = test_file(NAMESPACE, "test_example.py")
        assert run_cli([str(path), "--quiet"])[0] == 1


@pytest.mark.integration
class TestCliFileDiscovery:
    def test_scans_directory_recursively(
        self, run_cli: RunCli, tmp_path: Path
    ) -> None:
        subdir = tmp_path / "subdir"
        subdir.mkdir()
        (tmp_path / "test_root.py").write_text(NAMESPACE)
        (subdir / "test_nested.py").write_text(NAMESPACE)
        assert run_cli([str(tmp_path), "--count"])[1].strip() == "2"

    def test_exclude_patterns(self, run_cli: RunCli, tmp_path: Path) -> None:
        (tmp_path / "test_include.py").write_text(NAMESPACE)
        (tmp_path / "test_exclude.py").write_text(NAMESPACE)
        stdout = run_cli(
            [str(tmp_path), "--exclude", "**/test_exclude.py", "--count"]
        )[1]
        assert stdout.strip() == "1"

    def test_ignores_non_test_files(
        self, run_cli: RunCli, tmp_path: Path
    ) -> None:
        (tmp_path / "test_valid.py").write_text(NAMESPACE)
        (tmp_path / "helpers.py").write_text(NAMESPACE)
        assert run_cli([str(tmp_path), "--count"])[1].strip() == "1"

    def test_ignores_non_python_files_in_a_directory(
        self, run_cli: RunCli, tmp_path: Path
    ) -> None:
        (tmp_path / "test_valid.py").write_text(NAMESPACE)
        (tmp_path / "notes.txt").write_text("not python")
        assert run_cli([str(tmp_path), "--count"])[1].strip() == "1"

    def test_exclude_matches_filename(
        self, run_cli: RunCli, tmp_path: Path
    ) -> None:
        (tmp_path / "test_keep.py").write_text(NAMESPACE)
        (tmp_path / "test_skip.py").write_text(NAMESPACE)
        stdout = run_cli(
            [str(tmp_path), "--exclude", "test_skip.py", "--count"]
        )[1]
        assert stdout.strip() == "1"


@pytest.mark.integration
class TestCliFailFast:
    def test_stops_after_first_finding(
        self, run_cli: RunCli, tmp_path: Path
    ) -> None:
        (tmp_path / "test_a.py").write_text(NAMESPACE)
        (tmp_path / "test_b.py").write_text(NAMESPACE)
        stdout = run_cli([str(tmp_path), "--fail-fast"])[1]
        assert len([ln for ln in stdout.strip().split("\n") if ln]) == 1

    def test_returns_exit_code_1(self, run_cli: RunCli, tmp_path: Path) -> None:
        (tmp_path / "test_single.py").write_text(NAMESPACE)
        assert run_cli([str(tmp_path), "--fail-fast"])[0] == 1


@pytest.mark.integration
class TestCliVerbose:
    def test_verbose_shows_scanning_info(
        self, run_cli: RunCli, test_file: MakeFile
    ) -> None:
        path = test_file(MODULE_LEVEL_TESTS, "test_v.py")
        assert "Scanning" in run_cli([str(path), "--verbose"])[1]

    def test_verbose_shows_files_scanned(
        self, run_cli: RunCli, test_file: MakeFile
    ) -> None:
        path = test_file(MODULE_LEVEL_TESTS, "test_v.py")
        assert "Files scanned:" in run_cli([str(path), "--verbose"])[1]

    def test_verbose_shows_exclude_patterns(
        self, run_cli: RunCli, tmp_path: Path
    ) -> None:
        (tmp_path / "test_x.py").write_text(MODULE_LEVEL_TESTS)
        stdout = run_cli(
            [str(tmp_path), "--verbose", "--exclude", "conftest.py"]
        )[1]
        assert "Excluding patterns:" in stdout

    def test_verbose_shows_findings(
        self, run_cli: RunCli, test_file: MakeFile
    ) -> None:
        path = test_file(NAMESPACE, "test_v.py")
        assert "Found:" in run_cli([str(path), "--verbose"])[1]

    def test_verbose_shows_skipped_excluded(
        self, run_cli: RunCli, tmp_path: Path
    ) -> None:
        (tmp_path / "test_a.py").write_text(MODULE_LEVEL_TESTS)
        (tmp_path / "test_b.py").write_text(MODULE_LEVEL_TESTS)
        stdout = run_cli(
            [str(tmp_path), "--verbose", "--exclude", "test_b.py"]
        )[1]
        assert "Skipping (excluded):" in stdout

    def test_verbose_shows_errors(
        self, run_cli: RunCli, tmp_path: Path
    ) -> None:
        (tmp_path / "test_ok.py").write_text(MODULE_LEVEL_TESTS)
        stdout = run_cli([str(tmp_path), "missing.py", "--verbose"])[1]
        assert "Errors occurred" in stdout

    def test_verbose_run_with_errors_exits_2(
        self, run_cli: RunCli, tmp_path: Path
    ) -> None:
        (tmp_path / "test_ok.py").write_text(MODULE_LEVEL_TESTS)
        assert run_cli([str(tmp_path), "missing.py", "--verbose"])[0] == 2


@pytest.mark.integration
class TestCliErrorsAndGlobs:
    def test_syntax_error_exits_2(
        self, run_cli: RunCli, test_file: MakeFile
    ) -> None:
        path = test_file("class TestBroken( invalid", "test_broken.py")
        assert run_cli([str(path)])[0] == 2

    def test_syntax_error_reports_error(
        self, run_cli: RunCli, test_file: MakeFile
    ) -> None:
        path = test_file("class TestBroken( invalid", "test_broken.py")
        assert "syntax" in run_cli([str(path)])[2].lower()

    def test_glob_expands_to_directories(
        self, run_cli: RunCli, tmp_path: Path
    ) -> None:
        subdir = tmp_path / "suite"
        subdir.mkdir()
        (subdir / "test_a.py").write_text(NAMESPACE)
        assert run_cli([f"{tmp_path}/*", "--count"])[1].strip() == "1"

    @pytest.mark.usefixtures("broken_symlink")
    def test_glob_ignores_broken_symlinks(
        self, run_cli: RunCli, tmp_path: Path
    ) -> None:
        (tmp_path / "test_real.py").write_text(NAMESPACE)
        assert run_cli([f"{tmp_path}/test_*.py", "--count"])[1].strip() == "1"

    def test_deduplicates_files(
        self, run_cli: RunCli, test_file: MakeFile
    ) -> None:
        path = test_file(NAMESPACE, "test_dup.py")
        assert run_cli([str(path), str(path), "--count"])[1].strip() == "1"


@pytest.mark.integration
class TestNamespacesAreRefused:
    def test_refuses_a_namespace_of_one_method(
        self, run_cli: RunCli, test_file: MakeFile
    ) -> None:
        path = test_file(NAMESPACE_WITH_ONE_METHOD, "test_one.py")
        assert run_cli([str(path)])[0] == 1

    def test_refuses_a_namespace_of_async_methods(
        self, run_cli: RunCli, test_file: MakeFile
    ) -> None:
        path = test_file(ASYNC_NAMESPACE, "test_async.py")
        assert run_cli([str(path)])[0] == 1

    def test_refuses_an_empty_namespace(
        self, run_cli: RunCli, test_file: MakeFile
    ) -> None:
        path = test_file(EMPTY_NAMESPACE, "test_empty.py")
        assert run_cli([str(path)])[0] == 1

    def test_refuses_a_namespace_carrying_a_docstring(
        self, run_cli: RunCli, test_file: MakeFile
    ) -> None:
        path = test_file(NAMESPACE_WITH_DOCSTRING, "test_doc.py")
        assert run_cli([str(path)])[0] == 1

    def test_refuses_a_namespace_of_parametrized_methods(
        self, run_cli: RunCli, test_file: MakeFile
    ) -> None:
        path = test_file(PARAMETRIZED_TESTS, "test_param.py")
        assert run_cli([str(path)])[0] == 1

    def test_refuses_a_namespace_of_otherwise_decorated_methods(
        self, run_cli: RunCli, test_file: MakeFile
    ) -> None:
        path = test_file(SUBSCRIPT_DECORATED_TESTS, "test_sub.py")
        assert run_cli([str(path)])[0] == 1

    def test_refuses_a_namespace_nested_in_a_namespace(
        self, run_cli: RunCli, test_file: MakeFile
    ) -> None:
        path = test_file(NAMESPACE_INSIDE_A_NAMESPACE, "test_nested.py")
        assert run_cli([str(path), "--count"])[1].strip() == "2"

    def test_names_the_refused_class(
        self, run_cli: RunCli, test_file: MakeFile
    ) -> None:
        path = test_file(NAMESPACE, "test_named.py")
        assert "TestThing" in run_cli([str(path)])[1]


@pytest.mark.integration
class TestHoldersAreAllowed:
    def test_allows_an_inheritance_stub(
        self, run_cli: RunCli, test_file: MakeFile
    ) -> None:
        path = test_file(INHERITANCE_STUB, "test_stub.py")
        assert run_cli([str(path)])[0] == 0

    def test_allows_a_stub_that_adds_a_test(
        self, run_cli: RunCli, test_file: MakeFile
    ) -> None:
        path = test_file(INHERITANCE_STUB_WITH_METHOD, "test_stub.py")
        assert run_cli([str(path)])[0] == 0

    def test_allows_a_class_keyword(
        self, run_cli: RunCli, test_file: MakeFile
    ) -> None:
        path = test_file(KEYWORD_BASE, "test_meta.py")
        assert run_cli([str(path)])[0] == 0

    def test_allows_a_decorated_class(
        self, run_cli: RunCli, test_file: MakeFile
    ) -> None:
        path = test_file(DECORATED_CLASS, "test_marked.py")
        assert run_cli([str(path)])[0] == 0

    def test_allows_an_attribute(
        self, run_cli: RunCli, test_file: MakeFile
    ) -> None:
        path = test_file(CLASS_ATTRIBUTE, "test_attr.py")
        assert run_cli([str(path)])[0] == 0

    def test_allows_an_annotated_attribute(
        self, run_cli: RunCli, test_file: MakeFile
    ) -> None:
        path = test_file(ANNOTATED_ATTRIBUTE, "test_attr.py")
        assert run_cli([str(path)])[0] == 0

    def test_allows_a_declared_attribute(
        self, run_cli: RunCli, test_file: MakeFile
    ) -> None:
        path = test_file(DECLARED_ATTRIBUTE, "test_attr.py")
        assert run_cli([str(path)])[0] == 0

    def test_allows_a_fixture(
        self, run_cli: RunCli, test_file: MakeFile
    ) -> None:
        path = test_file(FIXTURE_HOLDER, "test_fixture.py")
        assert run_cli([str(path)])[0] == 0

    def test_allows_a_called_fixture(
        self, run_cli: RunCli, test_file: MakeFile
    ) -> None:
        path = test_file(CALLED_FIXTURE_HOLDER, "test_fixture.py")
        assert run_cli([str(path)])[0] == 0

    def test_allows_an_unqualified_fixture(
        self, run_cli: RunCli, test_file: MakeFile
    ) -> None:
        path = test_file(BARE_FIXTURE_HOLDER, "test_fixture.py")
        assert run_cli([str(path)])[0] == 0

    def test_allows_an_autouse_fixture(
        self, run_cli: RunCli, test_file: MakeFile
    ) -> None:
        path = test_file(AUTOUSE_FIXTURE_HOLDER, "test_fixture.py")
        assert run_cli([str(path)])[0] == 0

    def test_allows_a_fixture_named_like_a_test(
        self, run_cli: RunCli, test_file: MakeFile
    ) -> None:
        path = test_file(FIXTURE_NAMED_LIKE_A_TEST, "test_fixture.py")
        assert run_cli([str(path)])[0] == 0

    def test_allows_a_static_helper(
        self, run_cli: RunCli, test_file: MakeFile
    ) -> None:
        path = test_file(HELPER_HOLDER, "test_helper.py")
        assert run_cli([str(path)])[0] == 0

    def test_allows_a_plain_helper(
        self, run_cli: RunCli, test_file: MakeFile
    ) -> None:
        path = test_file(PLAIN_HELPER_HOLDER, "test_helper.py")
        assert run_cli([str(path)])[0] == 0

    def test_allows_a_setup_method(
        self, run_cli: RunCli, test_file: MakeFile
    ) -> None:
        path = test_file(SETUP_METHOD_HOLDER, "test_setup.py")
        assert run_cli([str(path)])[0] == 0

    def test_allows_module_level_tests(
        self, run_cli: RunCli, test_file: MakeFile
    ) -> None:
        path = test_file(MODULE_LEVEL_TESTS, "test_module.py")
        assert run_cli([str(path)])[0] == 0

    def test_allows_a_class_named_otherwise(
        self, run_cli: RunCli, test_file: MakeFile
    ) -> None:
        path = test_file(NON_TEST_CLASS, "test_other.py")
        assert run_cli([str(path)])[0] == 0

    def test_allows_a_suite_a_function_produces(
        self, run_cli: RunCli, test_file: MakeFile
    ) -> None:
        path = test_file(FACTORY_SUITE, "test_factory.py")
        assert run_cli([str(path)])[0] == 0

    def test_allows_a_suite_an_async_function_produces(
        self, run_cli: RunCli, test_file: MakeFile
    ) -> None:
        path = test_file(ASYNC_FACTORY_SUITE, "test_factory.py")
        assert run_cli([str(path)])[0] == 0


@pytest.mark.integration
class TestMainModuleAndEdgeCases:
    def test_main_module_runs(self, tmp_path: Path) -> None:
        path = tmp_path / "test_main.py"
        path.write_text(MODULE_LEVEL_TESTS)
        result = subprocess.run(
            [
                sys.executable,
                "-m",
                "assert_pytest_class_holds_state",
                str(path),
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        assert result.returncode == 0

    def test_main_module_import(self) -> None:
        sys.modules.pop("assert_pytest_class_holds_state.__main__", None)
        with patch("assert_pytest_class_holds_state.cli.main") as mock_main:
            importlib.import_module("assert_pytest_class_holds_state.__main__")
            assert mock_main.called

    def test_glob_matching_directory(
        self, run_cli: RunCli, tmp_path: Path
    ) -> None:
        subdir = tmp_path / "subdir"
        subdir.mkdir()
        (subdir / "test_in_sub.py").write_text(NAMESPACE)
        assert run_cli([f"{tmp_path}/sub*", "--count"])[1].strip() == "1"

    def test_duplicate_via_different_paths(
        self, run_cli: RunCli, tmp_path: Path
    ) -> None:
        path = tmp_path / "test_x.py"
        path.write_text(NAMESPACE)
        other = str(tmp_path / "." / "test_x.py")
        assert run_cli([str(path), other, "--count"])[1].strip() == "1"

    def test_glob_no_matches_exits_2(
        self, run_cli: RunCli, tmp_path: Path
    ) -> None:
        assert run_cli([f"{tmp_path}/nonexistent_*.py"])[0] == 2

    def test_glob_no_matches_reports_not_found(
        self, run_cli: RunCli, tmp_path: Path
    ) -> None:
        stderr = run_cli([f"{tmp_path}/nonexistent_*.py"])[2]
        assert "not found" in stderr.lower()

    def test_glob_matching_file_directly(
        self, run_cli: RunCli, tmp_path: Path
    ) -> None:
        (tmp_path / "test_glob.py").write_text(NAMESPACE)
        assert run_cli([f"{tmp_path}/test_*.py", "--count"])[1].strip() == "1"

    def test_skips_non_python_files(
        self, run_cli: RunCli, tmp_path: Path
    ) -> None:
        txt = tmp_path / "test_file.txt"
        txt.write_text("not python")
        real = tmp_path / "test_real.py"
        real.write_text(NAMESPACE)
        stdout = run_cli([str(txt), str(real), "--count"])[1]
        assert stdout.strip() == "1"

    def test_skips_non_test_python_files(
        self, run_cli: RunCli, tmp_path: Path
    ) -> None:
        helper = tmp_path / "helpers.py"
        helper.write_text(NAMESPACE)
        real = tmp_path / "test_real.py"
        real.write_text(NAMESPACE)
        stdout = run_cli([str(helper), str(real), "--count"])[1]
        assert stdout.strip() == "1"

    def test_unreadable_file_exits_2(
        self, run_cli: RunCli, unreadable_file: Path
    ) -> None:
        assert run_cli([str(unreadable_file)])[0] == 2

    def test_unreadable_file_is_reported(
        self, run_cli: RunCli, unreadable_file: Path
    ) -> None:
        assert "error" in run_cli([str(unreadable_file)])[2].lower()
