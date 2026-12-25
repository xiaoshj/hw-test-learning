import pytest
from drivers.mock_driver import MockSerialDriver


@pytest.fixture
def board_driver():
    d = MockSerialDriver()
    yield d
    d.close()
