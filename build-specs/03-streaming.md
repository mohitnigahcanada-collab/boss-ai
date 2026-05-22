# Spec: ~/Desktop/director/boss_stream.py

## Target file
~/Desktop/director/boss_stream.py  (NEW file — do not modify boss.py)

## Purpose
Streaming CLI variant of boss.py. Runs director.run() in a background thread
while simultaneously tailing the active office log live to the terminal.
User sees the office working in real-time instead of waiting silently.

## Usage
~/langgraph-env/bin/python boss_stream.py "some goal"

## Exact implementation

### Imports
import sys, time, threading
from pathlib import Path
from director import run
from office_spawner import OFFICE_LOGS

DIRECTOR_DIR = Path(__file__).resolve().parent
MISSION_FILE = DIRECTOR_DIR / "boss-system" / "missions" / "current.md"

### _get_active_log() -> Path | None
- Read MISSION_FILE if it exists
- Parse lines for "Office: <name>" → extract name (strip whitespace, lowercase)
- Return OFFICE_LOGS.get(name) (a Path) or None
- Return None if file missing or no Office line
- If office is "director": return None (no log to tail)

### _tail_log(path: Path, stop_event: threading.Event)
- offset = 0
- While not stop_event.is_set():
  - If path.exists():
    - new_size = path.stat().st_size
    - If new_size > offset:
      - chunk = path.read_bytes()[offset:new_size].decode(errors="replace")
      - For each line in chunk.splitlines(): print(f"  [live] {line}")
      - offset = new_size
  - time.sleep(0.3)

### main()
1. goal = sys.argv[1].strip() if len(sys.argv) > 1 else input("Boss goal: ").strip()
2. If not goal: sys.exit("No goal provided.")
3. print(f"\n=== Streaming Boss: {goal} ===\n")

4. shared = {}  # will hold {"state": ..., "error": ...}
5. stop_event = threading.Event()

6. def _run():
       try: shared["state"] = run(goal)
       except Exception as exc: shared["error"] = exc
       finally: stop_event.set()

7. thread = threading.Thread(target=_run, daemon=True)
8. thread.start()

9. # Wait briefly for mission file to be written by execute_node
   time.sleep(1.5)
   log_path = _get_active_log()
   tail_thread = None
   if log_path:
       print(f"[tailing {log_path.name}]\n")
       tail_thread = threading.Thread(target=_tail_log, args=(log_path, stop_event), daemon=True)
       tail_thread.start()

10. # Show elapsed while running
    start = time.time()
    while thread.is_alive():
        elapsed = int(time.time() - start)
        if elapsed % 10 == 0 and elapsed > 0:
            print(f"  [...{elapsed}s elapsed]", flush=True)
        time.sleep(1)

11. thread.join(timeout=300)
    stop_event.set()
    if tail_thread: tail_thread.join(timeout=2)

12. If "error" in shared:
        print(f"\nERROR: {shared['error']}")
        sys.exit(1)

13. state = shared.get("state", {})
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

### if __name__ == "__main__": main()

### Constraints
- New file only. Do NOT touch boss.py, director.py, office_spawner.py
- stdlib + director/office_spawner imports only
- Must complete (not hang) — thread.join has timeout=300

## Verification
~/langgraph-env/bin/python boss_stream.py "echo streaming_works"
# Must print the === header, then result within 30s
# Must print "streaming_works" in the result
