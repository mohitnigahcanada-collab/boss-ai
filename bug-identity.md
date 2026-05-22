# Bug Identity — Boss System Director

> Two bugs breaking the mission pipeline. Read all sections, then fix both.

---

## Project Overview

**Location:** `/home/mohit/Desktop/director/`
**Python:** `~/langgraph-env/bin/python` (has langgraph, mcp, openai, requests)
**Architecture:**
```
boss.py (CLI) → director.py (run()) → app.invoke() → StateGraph nodes
                                                          ├── context_node
                                                          ├── classify_node  
                                                          ├── risk_node
                                                          ├── design_review_node  → create_mission()
                                                          ├── execute_node        → spawn_office() → opencode subprocess
                                                          ├── validate_node       → validation_gate.run_validation()
                                                          ├── audit_node          → audit_panel.run_audit()
                                                          ├── judge_node          → result_judge.judge()
                                                          ├── repair_node         → repair_runner + re-execute
                                                          ├── receipt_node
                                                          ├── report_node
                                                          └── learn_node
```

**Also:** `director_mcp_server.py` — MCP server on port 8002. Claude.ai fires tasks via `run_task` MCP tool. Uses `asyncio.to_thread(director.run, ...)` which runs in Python's default thread pool.

---

## Bug #1 — Hardcoded `foo.txt` in Validation Gate

### File: `validation_gate.py` lines 30-41

```python
if "foo.txt" in task or "file" in task.lower():
    target = mission_path / "foo.txt"       # ALWAYS checks foo.txt
    if target.exists():
        validators["expected_file_created"] = "pass"
        content = target.read_text()
        if "Hello" in task and content.strip() == "Hello":  # ALSO hardcoded!
            validators["expected_content_match"] = "pass"
        else:
            validators["expected_content_match"] = "uncertain"
    else:
        validators["expected_file_created"] = "fail"
        failures.append("Expected file foo.txt not found")
```

### What happens:

When task = `"Create a file chain_1.txt with content Step_1"`:
1. `"file" in task.lower()` is True → enters the if block
2. Checks if `foo.txt` exists → nope, the file is `chain_1.txt`
3. Reports `"Expected file foo.txt not found"` → **wrong!**
4. Also checks `"Hello" in task` → nope, content is `Step_1`
5. Returns FAIL

### Evidence from current.md:

```
## Validation
Decision: FAIL

Evidence:
- expected_file_created: fail

Failures:
- Expected file foo.txt not found
```

### Root cause:

The validation gate **guesses** filenames instead of **parsing** them from the task string. Someone hardcoded `foo.txt` as a test and never generalized it.

### Required fix:

Replace the hardcoded check with dynamic extraction:

```python
import re

# Extract filename from "Create a file <filename>" pattern
file_match = re.search(r"file (\S+)", task)
# Extract content from "with (content|text) <content>" pattern  
content_match = re.search(r"(?:content|text) (.+)", task)

if file_match:
    expected_file = file_match.group(1)
    target = mission_path / expected_file
    if target.exists():
        validators["expected_file_created"] = "pass"
        content = target.read_text()
        if content_match and content.strip() == content_match.group(1).strip():
            validators["expected_content_match"] = "pass"
        else:
            validators["expected_content_match"] = "uncertain"
    else:
        # Fallback: list all files in mission dir, check the most recently created
        mission_files = [f for f in mission_path.iterdir() if f.is_file()]
        txt_files = [f for f in mission_files if f.suffix in ('.txt', '.md', '.py', '.json', '.csv')]
        if txt_files:
            newest = max(txt_files, key=lambda f: f.stat().st_mtime)
            validators["expected_file_created"] = f"uncertain (found {newest.name} instead)"
        else:
            validators["expected_file_created"] = "fail"
            failures.append(f"Expected file {expected_file} not found")
```

---

## Bug #2 — Parallel Execution Race Condition

### File: `director_mcp_server.py` lines 71-77

```python
@call_tool()
async def call_tool(name, arguments):
    if name == "run_task":
        goal = arguments.get("goal", "")
        try:
            import director
            state = await asyncio.to_thread(
                director.run, goal, client=client, preferred_office=preferred_office
            )
```

### File: `director.py` lines 536-549

```python
def run(user_task, force_approve=False, client="", preferred_office=""):
    initial = {"user_task": user_task}
    ...
    return app.invoke(initial)  # <-- NO LOCK, any thread can call this
```

### What happens:

1. Claude.ai (or any MCP client) fires **multiple `run_task` calls simultaneously**
2. MCP server uses `asyncio.to_thread()` → each call runs in a **separate thread** via Python's default `ThreadPoolExecutor` (pool size = min(32, cpu_count+4))
3. All threads call `director.run()` → `app.invoke(initial)` simultaneously
4. Inside `app.invoke()`, the LangGraph state machine runs through nodes that:
   - Call `create_mission()` — race on directory creation
   - Call `spawn_office()` — race on writing `current.md` (SINGLE FILE!)
   - Call OpenCode subprocesses — race on model_pool API calls
   - Write `execution.md` — race on file writes
   - Call validation/audit — race on reading partial results

### Evidence from director.log (using `strings` to extract from binary log):

```
TASK STARTED office=opencode task=Create a file sync_1.txt with text sync1
TASK STARTED office=opencode task=Create a file sync_6.txt with text sync6  
TASK STARTED office=opencode task=Create a file sync_3.txt with text sync3
TASK STARTED office=opencode task=Create a file sync_5.txt with text sync5
TASK RESULT office=opencode    ← 8 of these in a row, no way to match
TASK RESULT office=opencode    ← which result belongs to which task
TASK RESULT office=opencode    ← results got crossed between threads
```

### The CRITICAL secondary race: `current.md`

Look at `office_spawner.py` line 133-137:

```python
def _write_mission(task, office_name, model):
    MISSION_FILE.write_text(
        f"# Current Mission\n\nOffice: {office_name}\nModel: {model}\n\n## Task\n{task}\n"
    )
```

This writes to a **single shared file** `boss-system/missions/current.md`. When 8 tasks run in parallel, they ALL overwrite this file. OpenCode subprocesses read this file to know what to do — so they get the WRONG task.

### Effects:

| Symptom | Cause |
|---------|-------|
| All 8 sync tasks fail | Each thread writes current.md → OpenCode reads wrong task |
| Log shows TASK RESULT ×8 with no ordering | Thread pool returns results in any order |
| Mission folders exist but files inside are wrong | Race on create_mission + execution.md writes |
| Some tasks get other task's results | `app.invoke()` state machine is not thread-safe |

### Root cause:

`director.run()` has no concurrency control. It calls `app.invoke()` which is NOT thread-safe. The MCP server fires parallel requests via `asyncio.to_thread()`, creating 8 concurrent `app.invoke()` calls that trample each other.

### Required fix — Option A (Simple, 2 lines):

```python
import threading

_run_lock = threading.Lock()  # ADD THIS

def run(user_task, force_approve=False, client="", preferred_office=""):
    initial = {"user_task": user_task}
    ...
    with _run_lock:  # ADD THIS — serialize all invocations
        return app.invoke(initial)
```

This serializes all `director.run()` calls. One task runs at a time. Zero race conditions. Tasks queue up in the MCP server and execute sequentially.

### Required fix — Option B (True Parallel, Complex):

Instead of locking, spawn each task in an **isolated subprocess with its own git worktree**:

1. MCP server receives N tasks
2. For each: `git worktree add /tmp/task-<id> <branch>`
3. Spawn: `subprocess.run([python, director.py, task], cwd=/tmp/task-<id>)`
4. Each subprocess has isolated directory, isolated `app.invoke()`, isolated state
5. Collect results, `git worktree remove /tmp/task-<id>`

**Trade-off:** More complex, more disk space, but true parallel execution.

---

## Files You Need to Edit

| File | Bug | Lines | What to Change |
|------|-----|-------|---------------|
| `validation_gate.py` | #1 | 30-41 | Extract filename/content from task string instead of hardcoding `foo.txt` |
| `director.py` | #2 | 536-549 | Add `threading.Lock` around `app.invoke()` |
| `director_mcp_server.py` | #2 | 72-77 | Optional: add logging for queue wait time |

---

## How to Test

After fixing both bugs:

1. **Test Bug #1 fix:**
```bash
cd ~/Desktop/director && ~/langgraph-env/bin/python -c "
from validation_gate import run_validation
from pathlib import Path

# Create a temp mission dir with test file
import tempfile, os
tmp = Path('/tmp/test_validation')
tmp.mkdir(exist_ok=True)
(tmp / 'execution.md').write_text('test output here for the execution file')
(tmp / 'chain_1.txt').write_text('Step_1')

result = run_validation(tmp, task='Create a file chain_1.txt with content Step_1')
print('Result:', result)
assert result['decision'] == 'PASS', f'Expected PASS, got {result}'
print('BUG #1 FIX VERIFIED: validation correctly found chain_1.txt')
"
```

2. **Test Bug #2 fix:**
```bash
# Start the MCP server, then fire 8 parallel requests
curl -s -X POST http://localhost:8002/mcp \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","method":"tools/call","params":{"name":"run_task","arguments":{"goal":"echo test1"}}}' &
curl -s -X POST http://localhost:8002/mcp \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","method":"tools/call","params":{"name":"run_task","arguments":{"goal":"echo test2"}}}' &
wait
```
Verify they ran sequentially (different timestamps in log) without crossing results.

3. **Repair the stuck chain_1 mission:**
```bash
cd ~/Desktop/director && ~/langgraph-env/bin/python boss.py \
  "Create a file chain_1.txt with content Step_1"
```
Then check `boss-system/missions/current.md` shows `Decision: PASS` in validation.

---

## Summary

| Bug | Severity | Complexity | Fix Time |
|-----|----------|-----------|----------|
| #1: `foo.txt` hardcoded | High — all file tasks fail validation | Low — regex extraction (~10 lines) | 5 min |
| #2: No lock on `app.invoke()` | Critical — parallel tasks corrupt state | Low — threading.Lock (2 lines) | 2 min |
