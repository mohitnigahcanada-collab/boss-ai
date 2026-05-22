# Spec: TASKS_PHASE2.md + selfbuild.py --tasks flag

---

## File 1: ~/Desktop/director/TASKS_PHASE2.md  (NEW)

Write this file with EXACTLY this content:

```
# Self-Build Queue — Phase 2

- [ ] Create ~/Desktop/director/router_weights.py: a module with adjusted_route(task: str) that calls model_router.classify_task(task) to get a RouteDecision, then checks lesson_store.success_rate(decision["office"]) — if the rate is not None and below 0.3, downgrades opencode→director and agy→opencode; returns the (possibly adjusted) RouteDecision dict.
- [ ] Create ~/Desktop/director/healthcheck.py: a script that checks all Boss System services — imports capabilities.health(), checks BuilderBrain at http://127.0.0.1:8765/status with a 3s timeout, prints a status table with columns Service | Status | Detail; exits 0 if all critical services OK, exits 1 if any critical service is down. Critical = director kernel + model_pool. Non-critical = BuilderBrain, dashboard.
- [ ] Create ~/Desktop/director/watchdog.py: a script that runs forever (while True / sleep 30) monitoring boss-system/logs/office3.log and boss-system/logs/selfbuild.log; if either log has not changed in 10 minutes AND a known-running PID is alive, kill the PID and log "WATCHDOG KILLED <process> at <ts>" to boss-system/watchdog.log; restart the process with the last known command. Read/write a state file boss-system/watchdog_state.json to track PIDs and last-command.
```

---

## File 2: Add --tasks flag to selfbuild.py (if not already present)

### Check first
Look at selfbuild.py's argparse block and run_build() to see if --tasks already exists.
If it already exists: SKIP this change entirely.

### If missing, make these TWO edits to selfbuild.py:

#### Edit A: add --tasks argument
Find:
```python
    parser.add_argument("--status", action="store_true", help="Print task counts and exit")
```
Add immediately after:
```python
    parser.add_argument("--tasks", default=str(TASKS_FILE), metavar="PATH",
                        help="Tasks file to process (default: TASKS.md)")
```

#### Edit B: pass tasks path into functions
Find the main() function body after arg parsing. Change calls to status() and run_build()
so they use args.tasks path:
- If calling status(): pass the path as argument OR set TASKS_FILE = Path(args.tasks) before calling
- If calling run_build(): same

Simplest approach — add these two lines right after args = parser.parse_args():
```python
    global TASKS_FILE
    if args.tasks != str(TASKS_FILE):
        TASKS_FILE = Path(args.tasks)
```

---

## Verification

# TASKS_PHASE2.md exists
ls -la ~/Desktop/director/TASKS_PHASE2.md

# selfbuild --tasks flag works
~/langgraph-env/bin/python ~/Desktop/director/selfbuild.py --tasks ~/Desktop/director/TASKS_PHASE2.md --status
# Must print: "Tasks: 3 pending, 0 completed"

# Original TASKS.md still works
~/langgraph-env/bin/python ~/Desktop/director/selfbuild.py --status
# Must print: "Tasks: 0 pending, 6 completed"
