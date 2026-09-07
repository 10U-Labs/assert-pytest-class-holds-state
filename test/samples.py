from __future__ import annotations

NAMESPACE = """
class TestThing:
    def test_one(self):
        assert True

    def test_two(self):
        assert True
"""

NAMESPACE_WITH_ONE_METHOD = """
class TestThing:
    def test_only(self):
        assert True
"""

TWO_NAMESPACES = """
class TestFirst:
    def test_one(self):
        assert True


class TestSecond:
    def test_two(self):
        assert True
"""

EMPTY_NAMESPACE = """
class TestNothing:
    pass
"""

NAMESPACE_WITH_DOCSTRING = """
class TestThing:
    "A namespace."

    def test_one(self):
        assert True
"""

ASYNC_NAMESPACE = """
class TestThing:
    async def test_one(self):
        assert True
"""

INHERITANCE_STUB = """
class TestThing(SharedSuite):
    pass
"""

INHERITANCE_STUB_WITH_METHOD = """
class TestThing(SharedSuite):
    def test_extra(self):
        assert True
"""

KEYWORD_BASE = """
class TestThing(metaclass=Meta):
    def test_one(self):
        assert True
"""

DECORATED_CLASS = """
@pytest.mark.integration
class TestThing:
    def test_one(self):
        assert True
"""

CLASS_ATTRIBUTE = """
class TestThing:
    region = "us-east-2"

    def test_one(self):
        assert self.region
"""

ANNOTATED_ATTRIBUTE = """
class TestThing:
    region: str = "us-east-2"

    def test_one(self):
        assert self.region
"""

DECLARED_ATTRIBUTE = """
class TestThing:
    region: str

    def test_one(self):
        assert self.region
"""

FIXTURE_HOLDER = """
class TestThing:
    @pytest.fixture
    def client(self):
        return object()

    def test_one(self, client):
        assert client
"""

CALLED_FIXTURE_HOLDER = """
class TestThing:
    @pytest.fixture()
    def client(self):
        return object()

    def test_one(self, client):
        assert client
"""

BARE_FIXTURE_HOLDER = """
class TestThing:
    @fixture
    def client(self):
        return object()

    def test_one(self, client):
        assert client
"""

AUTOUSE_FIXTURE_HOLDER = """
class TestThing:
    @pytest.fixture(autouse=True)
    def setup_env(self, monkeypatch):
        monkeypatch.setenv("REGION", "us-east-2")

    def test_one(self):
        assert True
"""

FIXTURE_NAMED_LIKE_A_TEST = """
class TestThing:
    @pytest.fixture
    def test_client(self):
        return object()

    def test_one(self, test_client):
        assert test_client
"""

HELPER_HOLDER = """
class TestThing:
    @staticmethod
    def build():
        return object()

    def test_one(self):
        assert self.build()
"""

PLAIN_HELPER_HOLDER = """
class TestThing:
    def build(self):
        return object()

    def test_one(self):
        assert self.build()
"""

SETUP_METHOD_HOLDER = """
class TestThing:
    def setup_method(self):
        self.client = object()

    def test_one(self):
        assert self.client
"""

PARAMETRIZED_TESTS = """
class TestThing:
    @pytest.mark.parametrize("value", [1, 2])
    def test_one(self, value):
        assert value
"""

SUBSCRIPT_DECORATED_TESTS = """
class TestThing:
    @DECORATORS["retry"]
    def test_one(self):
        assert True
"""

FACTORY_SUITE = """
def create_suite(region):
    class TestThing:
        def test_one(self):
            assert region

    return TestThing
"""

ASYNC_FACTORY_SUITE = """
async def create_suite(region):
    class TestThing:
        def test_one(self):
            assert region

    return TestThing
"""

NAMESPACE_INSIDE_A_NAMESPACE = """
class TestOuter:
    class TestInner:
        def test_one(self):
            assert True

    def test_two(self):
        assert True
"""

NON_TEST_CLASS = """
class Helper:
    def test_one(self):
        assert True
"""

MODULE_LEVEL_TESTS = """
def test_one():
    assert True


def test_two():
    assert True
"""
