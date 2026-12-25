import pytest


@pytest.mark.parametrize(
    "cmd, expected",
    [
        ("LED ON", "OK LED=ON"),
        ("LED OFF", "OK LED=OFF"),
        ("STATUS?", "OK VER=1.2.3 LED=OFF"),
        ("RESET", "OK RESET"),
        ("HELLO", "ERR UNKNOWN_CMD"),
    ],
)
def test_commands(board_driver, cmd, expected):
    board_driver.send_line(cmd)
    assert board_driver.read_line() == expected


def test_state_persists_within_session(board_driver):
    board_driver.send_line("LED ON")
    assert board_driver.read_line() == "OK LED=ON"

    board_driver.send_line("STATUS?")
    assert board_driver.read_line() == "OK VER=1.2.3 LED=ON"


def test_timeout_returns_none_and_recovers(board_driver):
    board_driver.fail_next = True
    board_driver.send_line("STATUS?")
    assert board_driver.read_line() is None

    board_driver.send_line("STATUS?")
    assert board_driver.read_line() == "OK VER=1.2.3 LED=OFF"


def test_stress_toggle(board_driver):
    for _ in range(100):
        board_driver.send_line("LED ON")
        assert board_driver.read_line() == "OK LED=ON"

        board_driver.send_line("LED OFF")
        assert board_driver.read_line() == "OK LED=OFF"
