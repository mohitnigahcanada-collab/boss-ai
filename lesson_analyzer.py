#!/usr/bin/env python3
"""Analyze selfbuild.log and print pass/fail counts."""

import re
import sys
from pathlib import Path


def analyze_log(log_path: str = "boss-system/logs/selfbuild.log") -> None:
    path = Path(log_path)
    if not path.exists():
        print(f"Log file not found: {log_path}")
        sys.exit(1)

    content = path.read_text()

    passed = len(re.findall(r"SyntaxError: invalid syntax", content))
    failed = len(re.findall(r"syntax OK", content))

    total = passed + failed
    print(f"Total tasks: {total}")
    print(f"Passed: {failed}")
    print(f"Failed: {passed}")


if __name__ == "__main__":
    analyze_log()