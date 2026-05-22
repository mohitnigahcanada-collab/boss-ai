# Spec: ~/Desktop/director/watchdog.py

## Target file
~/Desktop/director/watchdog.py  (NEW)

## Purpose
Background daemon that monitors office logs for stalls and kills+restarts hung processes.
Run in background: ~/langgraph-env/bin/python watchdog.py &

## Constants
DIRECTOR_DIR = Path(__file__).resolve().parent
WATCHDOG_LOG  = DIRECTOR_DIR / "boss-system" / "watchdog.log"
STATE_FILE    = DIRECTOR_DIR / "boss-system" / "watchdog_state.json"
STALL_MINUTES = 10   # minutes of log silence before killing process
CHECK_INTERVAL = 30  # seconds between checks

## State file format (JSON)
{
  "office3": {"pid": 12345, "log": "boss-system/logs/office3.log", "last_cmd": ["bash","-lc","..."]},
  "selfbuild": {"pid": 0, "log": "boss-system/logs/selfbuild.log", "last_cmd": []}
}
Load on startup. Save after each change.

## Functions

### _wlog(msg: str)
- Append "[ISO-timestamp] msg\n" to WATCHDOG_LOG
- Also print to stdout

### _load_state() -> dict
- Read STATE_FILE as JSON. Return {} if missing or parse error.

### _save_state(state: dict)
- Write state as JSON to STATE_FILE (indent=2)

### _log_stalled(log_path: Path, stall_minutes: int) -> bool
- If log_path does not exist: return False
- mtime = log_path.stat().st_mtime
- Return (time.time() - mtime) > stall_minutes * 60

### _pid_alive(pid: int) -> bool
- If pid <= 0: return False
- Try: os.kill(pid, 0); return True
- Except ProcessLookupError/PermissionError: return False

### _kill_process(pid: int, name: str)
- _wlog(f"WATCHDOG KILLING {name} pid={pid}")
- Try: os.kill(pid, signal.SIGTERM); time.sleep(2)
  If still alive: os.kill(pid, signal.SIGKILL)
- Except: pass

### _restart_process(name: str, cmd: list, log_path: str) -> int
- If not cmd: return 0
- _wlog(f"WATCHDOG RESTARTING {name}")
- p = subprocess.Popen(cmd, text=True)
- return p.pid

## Main loop
```python
def main():
    WATCHDOG_LOG.parent.mkdir(parents=True, exist_ok=True)
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    _wlog("Watchdog started")
    state = _load_state()

    while True:
        for name, info in list(state.items()):
            log_path = DIRECTOR_DIR / info.get("log", "")
            pid = info.get("pid", 0)
            cmd = info.get("last_cmd", [])

            if not _pid_alive(pid):
                continue  # process not running, nothing to watch

            if _log_stalled(log_path, STALL_MINUTES):
                _wlog(f"STALL DETECTED: {name} log unchanged for {STALL_MINUTES}m")
                _kill_process(pid, name)
                new_pid = _restart_process(name, cmd, str(log_path))
                state[name]["pid"] = new_pid
                _save_state(state)

        time.sleep(CHECK_INTERVAL)

if __name__ == "__main__":
    main()
```

## Imports
import os, signal, subprocess, time, json
from pathlib import Path

## Constraints
- Do NOT modify any other file
- watchdog.py is standalone — no imports from director or office_spawner
- It only reads/writes logs and the state file

## Verification
~/langgraph-env/bin/python -c "import ast; ast.parse(open('watchdog.py').read()); print('syntax OK')"
~/langgraph-env/bin/python -c "
from watchdog import _log_stalled, _pid_alive, _load_state
from pathlib import Path
print('_pid_alive(0):', _pid_alive(0))
print('_pid_alive(1):', _pid_alive(1))
print('state:', _load_state())
print('watchdog PASS')
"
