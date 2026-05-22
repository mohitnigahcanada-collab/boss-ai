#!/home/mohit/langgraph-env/bin/python
"""Watchdog — monitors office logs for stalls, kills and restarts hung processes."""
import os
import signal
import subprocess
import time
import json
from pathlib import Path

DIRECTOR_DIR = Path(__file__).resolve().parent
WATCHDOG_LOG = DIRECTOR_DIR / "boss-system" / "watchdog.log"
STATE_FILE = DIRECTOR_DIR / "boss-system" / "watchdog_state.json"
STALL_MINUTES = 10
CHECK_INTERVAL = 30


def _wlog(msg: str) -> None:
    """Append a timestamped message to the watchdog log and print to stdout."""
    ts = time.strftime("%Y-%m-%dT%H:%M:%S")
    line = f"[{ts}] {msg}"
    WATCHDOG_LOG.parent.mkdir(parents=True, exist_ok=True)
    with WATCHDOG_LOG.open("a", encoding="utf-8") as f:
        f.write(line + "\n")
    print(line)


def _load_state() -> dict:
    """Load the watchdog state JSON. Return {} if missing or parse error."""
    try:
        return json.loads(STATE_FILE.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError, OSError):
        return {}


def _save_state(state: dict) -> None:
    """Save the watchdog state as JSON."""
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    STATE_FILE.write_text(json.dumps(state, indent=2), encoding="utf-8")


def _log_stalled(log_path: Path, stall_minutes: int) -> bool:
    """Return True if the log file hasn't changed in stall_minutes."""
    if not log_path.exists():
        return False
    mtime = log_path.stat().st_mtime
    return (time.time() - mtime) > stall_minutes * 60


def _pid_alive(pid: int) -> bool:
    """Return True if the process with the given PID is alive."""
    if pid <= 0:
        return False
    try:
        os.kill(pid, 0)
        return True
    except (ProcessLookupError, PermissionError):
        return False


def _kill_process(pid: int, name: str) -> None:
    """Kill a process, escalating from SIGTERM to SIGKILL."""
    _wlog(f"WATCHDOG KILLING {name} pid={pid}")
    try:
        os.kill(pid, signal.SIGTERM)
        time.sleep(2)
        if _pid_alive(pid):
            os.kill(pid, signal.SIGKILL)
    except Exception:
        pass


def _restart_process(name: str, cmd: list, log_path: str) -> int:
    """Restart a process. Return the new PID, or 0 if no command."""
    if not cmd:
        return 0
    _wlog(f"WATCHDOG RESTARTING {name}")
    p = subprocess.Popen(cmd, text=True)
    return p.pid


def main() -> None:
    """Main monitoring loop."""
    WATCHDOG_LOG.parent.mkdir(parents=True, exist_ok=True)
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    _wlog("Watchdog started")

    while True:
        state = _load_state()
        changed = False
        for name, info in list(state.items()):
            log_path = DIRECTOR_DIR / info.get("log", "")
            pid = info.get("pid", 0)
            cmd = info.get("last_cmd", [])

            if not _pid_alive(pid):
                continue

            if _log_stalled(log_path, STALL_MINUTES):
                _wlog(f"STALL DETECTED: {name} log unchanged for {STALL_MINUTES}m")
                _kill_process(pid, name)
                new_pid = _restart_process(name, cmd, str(log_path))
                state[name]["pid"] = new_pid
                changed = True

        if changed:
            _save_state(state)

        time.sleep(CHECK_INTERVAL)


if __name__ == "__main__":
    main()
