# Spec: ~/Desktop/director/office_tester.py

## Target file
~/Desktop/director/office_tester.py

## Purpose
Verifies each office can accept and run a task. Prints PASS/FAIL per office.
Exit 0 if all pass, exit 1 if any fail.

## Exact requirements

### Imports
sys, pathlib.Path, subprocess, time
from director import run
from office_spawner import spawn_office, wait_for_log_result, OFFICE_LOGS

### Test 1 — director office (fast, no spawn)
- Call: state = run("echo office_test_PASS")
- PASS if: "result" in state and "office_test_PASS" in state["result"]
- FAIL if: exception or result missing or string not found
- Print: "  [PASS] director  | result: <first 60 chars of result>"
         or "[FAIL] director  | <error>"

### Test 2 — opencode office (spawned, 60s timeout)
- Call: spawn = spawn_office("opencode", "echo OFFICE3_ONLINE", model="")
- Call: log_text = wait_for_log_result(spawn.log_file, timeout=60)
- Also check: Path("/tmp/boss_office3_test.txt") is NOT required — just check log_text is non-empty
- PASS if: log_text is not empty (opencode produced output)
- FAIL if: TimeoutError or log_text empty
- Print: "  [PASS] opencode  | log size: <bytes>" or "[FAIL] opencode  | <reason>"

### Summary line
Print: "\nResult: X/Y offices PASSING"

### Main guard
if __name__ == "__main__":
    run all tests, collect pass/fail, sys.exit(0 if all pass else 1)

### Constraints
- Do NOT modify any other file
- Use ~/langgraph-env/bin/python (shebang: #!/usr/bin/env python3)
- No new dependencies

## Verification
~/langgraph-env/bin/python office_tester.py
# Must print "Result: X/Y offices PASSING" within 90 seconds
# director test should always pass (it just runs echo)
# Script must not hang (both tests have internal timeouts)
