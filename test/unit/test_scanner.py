from __future__ import annotations

from test.helpers import parse_class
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
    NON_TEST_CLASS,
    PARAMETRIZED_TESTS,
    PLAIN_HELPER_HOLDER,
    SETUP_METHOD_HOLDER,
    SUBSCRIPT_DECORATED_TESTS,
    TWO_NAMESPACES,
)

import pytest

from assert_pytest_class_holds_state.scanner import (
    MESSAGE,
    Finding,
    holds_state,
    is_test_class,
    is_test_file,
    scan_file,
)

PATH = "test_example.py"


@pytest.mark.unit
class TestIsTestClass:
    def test_accepts_the_test_prefix(self) -> None:
        assert is_test_class("TestThing") is True

    def test_accepts_the_bare_prefix(self) -> None:
        assert is_test_class("Test") is True

    def test_rejects_another_name(self) -> None:
        assert is_test_class("Helper") is False

    def test_rejects_a_lowercase_prefix(self) -> None:
        assert is_test_class("testThing") is False

    def test_rejects_an_empty_name(self) -> None:
        assert is_test_class("") is False


@pytest.mark.unit
class TestIsTestFile:
    def test_accepts_the_test_prefix(self) -> None:
        assert is_test_file("test_example.py") is True

    def test_accepts_the_test_suffix(self) -> None:
        assert is_test_file("example_test.py") is True

    def test_accepts_a_path_below_a_directory(self) -> None:
        assert is_test_file("test/unit/test_example.py") is True

    def test_rejects_another_module(self) -> None:
        assert is_test_file("helpers.py") is False

    def test_rejects_a_conftest(self) -> None:
        assert is_test_file("conftest.py") is False


@pytest.mark.unit
class TestHoldsStateOnBases:
    def test_a_stub_holds_its_base(self) -> None:
        assert holds_state(parse_class(INHERITANCE_STUB)) is True

    def test_a_base_outweighs_a_test_method(self) -> None:
        node = parse_class(INHERITANCE_STUB_WITH_METHOD)
        assert holds_state(node) is True

    def test_a_class_keyword_counts_as_a_base(self) -> None:
        assert holds_state(parse_class(KEYWORD_BASE)) is True


@pytest.mark.unit
class TestHoldsStateOnDecorators:
    def test_a_decorated_class_holds_its_decorator(self) -> None:
        assert holds_state(parse_class(DECORATED_CLASS)) is True

    def test_a_decorated_method_does_not_count(self) -> None:
        assert holds_state(parse_class(PARAMETRIZED_TESTS)) is False

    def test_an_unrecognised_method_decorator_does_not_count(self) -> None:
        node = parse_class(SUBSCRIPT_DECORATED_TESTS)
        assert holds_state(node) is False


@pytest.mark.unit
class TestHoldsStateOnAssignments:
    def test_an_attribute_is_state(self) -> None:
        assert holds_state(parse_class(CLASS_ATTRIBUTE)) is True

    def test_an_annotated_attribute_is_state(self) -> None:
        assert holds_state(parse_class(ANNOTATED_ATTRIBUTE)) is True

    def test_a_declared_attribute_is_state(self) -> None:
        assert holds_state(parse_class(DECLARED_ATTRIBUTE)) is True

    def test_a_docstring_is_not_state(self) -> None:
        assert holds_state(parse_class(NAMESPACE_WITH_DOCSTRING)) is False


@pytest.mark.unit
class TestHoldsStateOnFunctions:
    def test_a_fixture_is_state(self) -> None:
        assert holds_state(parse_class(FIXTURE_HOLDER)) is True

    def test_a_called_fixture_is_state(self) -> None:
        assert holds_state(parse_class(CALLED_FIXTURE_HOLDER)) is True

    def test_an_unqualified_fixture_is_state(self) -> None:
        assert holds_state(parse_class(BARE_FIXTURE_HOLDER)) is True

    def test_an_autouse_fixture_is_state(self) -> None:
        assert holds_state(parse_class(AUTOUSE_FIXTURE_HOLDER)) is True

    def test_a_fixture_named_like_a_test_is_state(self) -> None:
        assert holds_state(parse_class(FIXTURE_NAMED_LIKE_A_TEST)) is True

    def test_a_static_helper_is_state(self) -> None:
        assert holds_state(parse_class(HELPER_HOLDER)) is True

    def test_a_plain_helper_is_state(self) -> None:
        assert holds_state(parse_class(PLAIN_HELPER_HOLDER)) is True

    def test_a_setup_method_is_state(self) -> None:
        assert holds_state(parse_class(SETUP_METHOD_HOLDER)) is True

    def test_test_methods_alone_are_not_state(self) -> None:
        assert holds_state(parse_class(NAMESPACE)) is False

    def test_async_test_methods_alone_are_not_state(self) -> None:
        assert holds_state(parse_class(ASYNC_NAMESPACE)) is False

    def test_an_empty_body_is_not_state(self) -> None:
        assert holds_state(parse_class(EMPTY_NAMESPACE)) is False


@pytest.mark.unit
class TestScanFile:
    def test_refuses_a_namespace(self) -> None:
        assert len(scan_file(PATH, NAMESPACE)) == 1

    def test_names_the_namespace(self) -> None:
        assert scan_file(PATH, NAMESPACE)[0].class_name == "TestThing"

    def test_reports_the_line_of_the_class_statement(self) -> None:
        assert scan_file(PATH, NAMESPACE)[0].line_number == 2

    def test_reports_the_path(self) -> None:
        assert scan_file(PATH, NAMESPACE)[0].path == PATH

    def test_refuses_every_namespace_in_a_module(self) -> None:
        assert len(scan_file(PATH, TWO_NAMESPACES)) == 2

    def test_allows_an_inheritance_stub(self) -> None:
        assert len(scan_file(PATH, INHERITANCE_STUB)) == 0

    def test_allows_a_fixture_holder(self) -> None:
        assert len(scan_file(PATH, FIXTURE_HOLDER)) == 0

    def test_allows_a_helper_holder(self) -> None:
        assert len(scan_file(PATH, HELPER_HOLDER)) == 0

    def test_allows_module_level_tests(self) -> None:
        assert len(scan_file(PATH, MODULE_LEVEL_TESTS)) == 0

    def test_ignores_a_class_named_otherwise(self) -> None:
        assert len(scan_file(PATH, NON_TEST_CLASS)) == 0

    def test_ignores_a_suite_a_function_produces(self) -> None:
        assert len(scan_file(PATH, FACTORY_SUITE)) == 0

    def test_ignores_a_suite_an_async_function_produces(self) -> None:
        assert len(scan_file(PATH, ASYNC_FACTORY_SUITE)) == 0

    def test_refuses_a_namespace_nested_in_a_namespace(self) -> None:
        assert len(scan_file(PATH, NAMESPACE_INSIDE_A_NAMESPACE)) == 2

    def test_raises_on_syntax_error(self) -> None:
        with pytest.raises(SyntaxError):
            scan_file(PATH, "class TestThing( broken syntax")


@pytest.mark.unit
class TestFinding:
    def test_str_names_the_path_line_and_class(self) -> None:
        finding = Finding(PATH, 10, "TestThing")
        assert str(finding).startswith("test_example.py:10:TestThing:")

    def test_str_ends_with_the_message(self) -> None:
        assert str(Finding(PATH, 10, "TestThing")).endswith(MESSAGE)

    def test_message_names_module_level(self) -> None:
        assert "module level" in MESSAGE

    def test_frozen(self) -> None:
        finding = Finding(PATH, 10, "TestThing")
        with pytest.raises(AttributeError):
            setattr(finding, "path", "other.py")
