# Spec: LangFlow isolated service + langflow_service.py

## What gets built
1. Isolated venv: ~/Desktop/director/.venv-langflow
2. LangFlow installed in that venv (headless, port 7860)
3. ~/Desktop/director/langflow_service.py — start/stop/status manager
4. ~/Desktop/director/langflow_client.py — verify/update the existing client

---

## Step A: Create .venv-langflow and install LangFlow

Run these shell commands (not Python — use subprocess or bash directly):

```bash
python3 -m venv ~/Desktop/director/.venv-langflow
~/Desktop/director/.venv-langflow/bin/pip install --quiet --upgrade pip
~/Desktop/director/.venv-langflow/bin/pip install --quiet langflow
```

This may take 2-5 minutes. If it fails due to a dependency conflict, try:
```bash
~/Desktop/director/.venv-langflow/bin/pip install --quiet langflow --no-deps
~/Desktop/director/.venv-langflow/bin/pip install --quiet langchain langchain-core httpx aiohttp
```

Verify install:
```bash
~/Desktop/director/.venv-langflow/bin/python -c "import langflow; print('langflow OK')"
```
If langflow import fails: try `pip install langflow==1.0.19` (pinned stable version).

---

## Step B: ~/Desktop/director/langflow_service.py  (NEW)

### Constants
VENV = Path("~/Desktop/director/.venv-langflow").expanduser()
LANGFLOW_BIN = VENV / "bin" / "langflow"
PORT = 7860
PID_FILE = Path("~/Desktop/director/boss-system/langflow.pid").expanduser()
LOG_FILE = Path("~/Desktop/director/boss-system/logs/langflow.log").expanduser()

### start() -> bool
- If already running (check PID_FILE + pid_alive): print "Already running"; return True
- cmd = [str(LANGFLOW_BIN), "run", "--host", "127.0.0.1", "--port", str(PORT),
         "--no-open-browser"]
- proc = subprocess.Popen(cmd, stdout=LOG_FILE.open("w"), stderr=subprocess.STDOUT)
- PID_FILE.write_text(str(proc.pid))
- Wait up to 15s for port to open: poll localhost:7860 every 1s
- Return True if port responds within 15s, False if timeout

### stop()
- Read PID from PID_FILE. Kill it (SIGTERM then SIGKILL after 3s).
- Remove PID_FILE.

### status() -> dict
- pid = int(PID_FILE.read_text()) if PID_FILE.exists() else 0
- running = pid_alive(pid) if pid else False
- port_open = check if localhost:7860 responds (urllib.request, 1s timeout, no error = True)
- Return {"running": running, "pid": pid, "port": PORT, "port_open": port_open}

### _pid_alive(pid) — same pattern as watchdog.py

### _port_open(port) -> bool
- Try: urllib.request.urlopen(f"http://127.0.0.1:{port}", timeout=1); return True
- Except: return False

### CLI
if __name__ == "__main__":
    import sys
    cmd = sys.argv[1] if len(sys.argv) > 1 else "status"
    if cmd == "start":  print(start())
    elif cmd == "stop": stop(); print("stopped")
    elif cmd == "status": print(status())
    else: print(f"Usage: langflow_service.py [start|stop|status]")

### Imports
import os, signal, subprocess, time, urllib.request
from pathlib import Path

---

## Step C: Update langflow_client.py (minimal — just verify it points to right URL)

Read existing ~/Desktop/director/langflow_client.py.
If LANGFLOW_URL or base_url is "http://localhost:7860" — leave it unchanged.
If it points somewhere else — update it to "http://127.0.0.1:7860".
No other changes.

---

## Verification

# Syntax check
~/langgraph-env/bin/python -c "import ast; ast.parse(open('langflow_service.py').read()); print('syntax OK')"

# Status (LangFlow not running yet — should show running: False)
~/langgraph-env/bin/python langflow_service.py status
# Expected: {'running': False, 'pid': 0, 'port': 7860, 'port_open': False}

# NOTE: Do NOT run langflow_service.py start during the build —
# LangFlow startup takes time and may not be needed until the user explicitly starts it.
# The install and service file are enough for now.
