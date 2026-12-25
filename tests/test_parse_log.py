from pathlib import Path
from parse_log import parse_log


def test_sample_log_counts():
    path = Path("logs/sample_board.log")
    result = parse_log(path)

    assert result["total_lines"] == 10
    assert result["stats"]["PASS"] ==3
    assert result["stats"]["FAIL"] == 1
    assert result["stats"]["ERROR"] == 1
    assert result["stats"]["INFO"] == 5


def test_sample_log_failures():
    result = parse_log(Path("logs/sample_board.log"))

    assert len(result["failures"]) == 2
    levels = [f["level"] for f in result["failures"]]
    assert levels == ["FAIL", "ERROR"]
    assert result["failures"][0]["module"] == "Serdes"
    assert "Lane1 error count 12" in result["failures"][0]["msg"]


def test_empty_file(tmp_path):
    log = tmp_path / "empty.log"
    log.write_text("", encoding="utf-8")

    result = parse_log(log)

    assert result["total_lines"] == 0
    assert result["failures"] == []
    assert result["stats"] == {"PASS": 0, "FAIL": 0, "ERROR": 0, "INFO": 0}


def test_ignore_unmatched_lines(tmp_path):
    log = tmp_path / "mixed.log"
    log.write_text(
        "garbage line without format\n"
        "2025-12-22 10:00:05 PASS  [PCIe] Link up\n"
        "another bad line\n",
        encoding="utf-8",
    )

    result = parse_log(log)

    assert result["total_lines"] == 1
    assert result["stats"]["PASS"] == 1
    assert result["failures"] == []
