# Spec: ~/Desktop/director/healthcheck.py

## Target file
~/Desktop/director/healthcheck.py  (NEW)

## Purpose
One-command system status check. Prints a table of every service/component.
Exit 0 if all CRITICAL services OK. Exit 1 if any critical service down.

## Run
~/langgraph-env/bin/python healthcheck.py

## Checks to run (in order)

### 1. director_kernel — CRITICAL
- Try: from director import run; run("echo healthcheck")
- PASS if result contains "healthcheck"
- FAIL with error message otherwise

### 2. model_pool — CRITICAL
- Try: import model_pool; r = model_pool.generate("say OK", system="Reply with just: OK")
- PASS if r is non-empty string
- FAIL with error message otherwise
- Timeout: wrap in threading.Timer(15, ...) to avoid hanging

### 3. builderbrain — non-critical
- Try: urllib.request.urlopen("http://127.0.0.1:8765/status", timeout=3)
- PASS if HTTP 200
- FAIL/SKIP if connection refused or timeout (not critical)

### 4. dashboard — non-critical
- Try: urllib.request.urlopen("http://localhost:9000/api/status", timeout=3)
- PASS if HTTP 200 and valid JSON
- FAIL/SKIP if not running (not critical)

### 5. langflow — non-critical
- Try: urllib.request.urlopen("http://localhost:7860", timeout=3)
- PASS if HTTP response received
- SKIP if not running

### 6. model_pool_log
- Check boss-system/logs/model_pool.log exists and size > 0
- PASS if exists, SKIP if not

## Output format
Print header: "=== Boss System Health Check ===\n"
For each check, one line:
  [OK  ] director_kernel    — <detail>
  [FAIL] model_pool         — <error>
  [SKIP] langflow           — not running (non-critical)

Final line:
  "Critical: X/Y OK" — then newline
  "Non-critical: X/Y OK"

## Imports
import sys, threading, urllib.request, json
from pathlib import Path
DIRECTOR_DIR = Path(__file__).resolve().parent

## Constraints
- Do NOT modify any other file
- Non-critical failures do not affect exit code
- All checks must complete within 20 seconds total

## Verification
~/langgraph-env/bin/python healthcheck.py
# Must print the health table and exit within 20 seconds
# director_kernel and model_pool checks must PASS (they are always available)
