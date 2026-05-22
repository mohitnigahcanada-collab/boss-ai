#!/usr/bin/env python3
"""Streaming CLI variant of boss.py — tails office log live while running."""
import sys
import time
import threading
from pathlib import Path

from director import run
from office_spawner import OFFICE_LOGS

DIRECTOR_DIR = Path(__file__).resolve().parent
MISSION_FILE = DIRECTOR_DIR / "boss-system" / "missions" / "current.md"


def _get_active_log() -> Path | None:
    """Read MISSION_FILE, extract office name, return corresponding log path."""
    if not MISSION_FILE.exists():
        return None
    text = MISSION_FILE.read_text(encoding="utf-8")
    for line in text.splitlines():
        if line.lower().startswith("office:"):
            name = line.split(":", 1)[1].strip().lower()
            if name == "director":
                return None
            return OFFICE_LOGS.get(name)
    return None


def _tail_log(path: Path, stop_event: threading.Event) -> None:
    """Tail a log file, printing new lines as they appear."""
    offset = 0
    while not stop_event.is_set():
        if path.exists():
            new_size = path.stat().st_size
            if new_size > offset:
                chunk = path.read_bytes()[offset:new_size].decode(errors="replace")
                for line in chunk.splitlines():
                    print(f"  [live] {line}")
                offset = new_size
        time.sleep(0.3)


def main() -> None:
    goal = sys.argv[1].strip() if len(sys.argv) > 1 else input("Boss goal: ").strip()
    if not goal:
        sys.exit("No goal provided.")

    print(f"\n=== Streaming Boss: {goal} ===\n")

    shared: dict = {}
    stop_event = threading.Event()

    def _run() -> None:
        try:
            shared["state"] = run(goal)
        except Exception as exc:
            shared["error"] = exc
        finally:
            stop_event.set()

    thread = threading.Thread(target=_run, daemon=True)
    thread.start()

    time.sleep(1.5)
    log_path = _get_active_log()
    tail_thread = None
    if log_path:
        print(f"[tailing {log_path.name}]\n")
        tail_thread = threading.Thread(target=_tail_log, args=(log_path, stop_event), daemon=True)
        tail_thread.start()

    start = time.time()
    while thread.is_alive():
        elapsed = int(time.time() - start)
        if elapsed % 10 == 0 and elapsed > 0:
            print(f"  [...{elapsed}s elapsed]", flush=True)
        time.sleep(1)

    thread.join(timeout=300)
    stop_event.set()
    if tail_thread:
        tail_thread.join(timeout=2)

    if "error" in shared:
        print(f"\nERROR: {shared['error']}")
        sys.exit(1)

    state = shared.get("state", {})
    print(f"\n{'='*40}")
    print(f"Office:  {state.get('office','?')}")
    print(f"Model:   {state.get('model','?')}")
    print(f"Routing: {state.get('route_reason','?')}")
    print(f"Risk:    {state.get('risk','?')}")
    if not state.get("approved", False):
        print("PENDING APPROVAL")
        sys.exit(2)
    print("---")
    print(state.get("result", ""))
    sys.exit(0)


if __name__ == "__main__":
    main()
