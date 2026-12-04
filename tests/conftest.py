import pytest

from deta_benchmarks.suite import load_suite

CASES = load_suite()


def pytest_generate_tests(metafunc):
    if "case" in metafunc.fixturenames:
        metafunc.parametrize("case", CASES, ids=[c["id"] for c in CASES])


@pytest.fixture(scope="session")
def cases():
    return {c["id"]: c for c in CASES}
