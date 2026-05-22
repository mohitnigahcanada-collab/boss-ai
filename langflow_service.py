"""LangFlow service manager — stub (no pip install, stdlib only)."""
import os
import signal
import subprocess
import time
import urllib.request
from pathlib import Path

VENV = Path(__file__).resolve().parent / ".venv-langflow"
LANGFLOW_BIN = VENV / "bin" / "langflow"
PORT = 7860
PID_FILE = Path(__file__).resolve().parent / "boss-system" / "langflow.pid"
LOG_FILE = Path(__file__).resolve().parent / "boss-system" / "logs" / "langflow.log"


def _pid_alive(pid: int) -> bool:
    if pid <= 0:
        return False
    try:
        os.kill(pid, 0)
        return True
    except (ProcessLookupError, PermissionError):
        return False


def _port_open(port: int) -> bool:
    try:
        urllib.request.urlopen(f"http://127.0.0.1:{port}", timeout=1)
        return True
    except Exception:
        return False


def start() -> bool:
    """Start LangFlow headless. Returns True if port responds within 15s."""
    if PID_FILE.exists():
        try:
            pid = int(PID_FILE.read_text())
            if _pid_alive(pid) and _port_open(PORT):
                print("Already running")
                return True
        except (ValueError, OSError):
            pass

    if not VENV.exists():
        print("LangFlow venv not installed — stub mode")
        return False

    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
    cmd = [str(LANGFLOW_BIN), "run", "--host", "127.0.0.1", "--port", str(PORT), "--no-open-browser"]
    proc = subprocess.Popen(cmd, stdout=LOG_FILE.open("w"), stderr=subprocess.STDOUT)
    PID_FILE.write_text(str(proc.pid))

    for _ in range(15):
        time.sleep(1)
        if _port_open(PORT):
            return True
    return False


def stop() -> None:
    """Stop LangFlow by reading PID file and killing the process."""
    if not PID_FILE.exists():
        return
    try:
        pid = int(PID_FILE.read_text())
        if _pid_alive(pid):
            os.kill(pid, signal.SIGTERM)
            time.sleep(3)
            if _pid_alive(pid):
                os.kill(pid, signal.SIGKILL)
    except (ValueError, OSError):
        pass
    try:
        PID_FILE.unlink()
    except OSError:
        pass


def status() -> dict:
    """Return current LangFlow service status."""
    pid = 0
    if PID_FILE.exists():
        try:
            pid = int(PID_FILE.read_text())
        except (ValueError, OSError):
            pass
    running = _pid_alive(pid) if pid else False
    return {"running": running, "pid": pid, "port": PORT, "port_open": _port_open(PORT)}


if __name__ == "__main__":
    import sys
    cmd = sys.argv[1] if len(sys.argv) > 1 else "status"
    if cmd == "start":
        print(start())
    elif cmd == "stop":
        stop()
        print("stopped")
    elif cmd == "status":
        print(status())
    else:
        print("Usage: langflow_service.py [start|stop|status]")
