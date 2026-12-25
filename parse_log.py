import argparse
import json
import re
from pathlib import Path

LINE_RE = re.compile(
    r"^(?P<time>\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})\s+"
    r"(?P<level>[A-Z]+)\s+"
    r"\[(?P<module>[^\]]+)\]\s*(?P<msg>.*)$"
)


def parse_log(path: Path):
    stats = {"PASS": 0, "FAIL": 0, "ERROR": 0, "INFO": 0}
    failures = []
    entries = []

    for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        m = LINE_RE.match(line.strip())
        if not m:
            continue
        item = m.groupdict()
        item["line"] = lineno
        entries.append(item)
        level = item["level"]
        stats[level] = stats.get(level, 0) + 1
        if level in ("FAIL", "ERROR"):
            failures.append(item)

    return {
        "file": str(path),
        "total_lines": len(entries),
        "stats": stats,
        "failures": failures,
    }


def main():
    parser = argparse.ArgumentParser(description="Parse board test log")
    parser.add_argument("logfile", type=Path)
    parser.add_argument("--json", action="store_true", help="print JSON")
    args = parser.parse_args()

    result = parse_log(args.logfile)

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return

    print(f"File: {result['file']}")
    print(f"Total parsed lines: {result['total_lines']}")
    print("Summary:")
    for k, v in result["stats"].items():
        print(f"  {k}: {v}")
    if result["failures"]:
        print("Failures:")
        for f in result["failures"]:
            print(f"  line {f['line']}: [{f['level']}] [{f['module']}] {f['msg']}")
    else:
        print("No failures.")


if __name__ == "__main__":
    main()
