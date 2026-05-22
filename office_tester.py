#!/usr/bin/env python3
"""Office verification tests for the Boss System."""
import sys
import time
from pathlib import Path

from director import run
from office_spawner import spawn_office, wait_for_log_result, OFFICE_LOGS


def test_director():
    """Test 1: director office — fast, no spawn."""
    try:
        state = run("echo office_test_PASS")
        result = state.get("result", "")
        if "office_test_PASS" in result:
            print(f"  [PASS] director  | result: {result.strip()[:60]}")
            return True
        print(f"  [FAIL] director  | result missing 'office_test_PASS'")
        return False
    except Exception as exc:
        print(f"  [FAIL] director  | {exc}")
        return False


def test_opencode():
    """Test 2: opencode office — spawned, 60s timeout."""
    try:
        spawn = spawn_office("opencode", "echo OFFICE3_ONLINE", model="")
        log_text = wait_for_log_result(spawn.log_file, timeout=60)
        if log_text.strip():
            print(f"  [PASS] opencode  | log size: {len(log_text)} bytes")
            return True
        print("  [FAIL] opencode  | log is empty")
        return False
    except TimeoutError as exc:
        print(f"  [FAIL] opencode  | timeout: {exc}")
        return False
    except Exception as exc:
        print(f"  [FAIL] opencode  | {exc}")
        return False


def main():
    results = []
    results.append(test_director())
    results.append(test_opencode())

    passed = sum(results)
    total = len(results)
    print(f"\nResult: {passed}/{total} offices PASSING")
    sys.exit(0 if passed == total else 1)


if __name__ == "__main__":
    main()
