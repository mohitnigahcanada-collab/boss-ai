# FIX_AND_UPGRADE.md — Boss System Complete Fix + Autonomy Upgrade

> **For opencode:** Read this entire file before touching a single file.
> Execute every section IN ORDER. Do not stop between sections.
> Do not ask for confirmation. Do not pause. Complete all 6 sections
> then write DONE.md with evidence of every fix.

---

## RULES (follow every one, no exceptions)

- Python: ALWAYS `/home/mohit/langgraph-env/bin/python` — never bare `python3`
- Working dir: `/home/mohit/Desktop/director/`
- No stubs, no TODOs, no `pass` as a fix — real implementations only
- After EVERY file edit: run it and confirm no syntax errors
- After ALL sections: run healthcheck and confirm Critical 2/2 OK
- Write results of every verification command into `DONE.md`

---

## SECTION 1 — Fix mcp_server_stdio.py syntax error

**Problem:** Line 58 has a missing closing `}` brace — file crashes on import.

**Steps:**
1. Read `/home/mohit/Desktop/director/mcp_server_stdio.py` fully
2. Find the malformed dict literal around line 58 and fix it
3. Verify: run this and confirm it outputs valid JSON with 4 tools:
```bash
echo '{"jsonrpc":"2.0","method":"tools/list","id":1}' | timeout 5 /home/mohit/langgraph-env/bin/python /home/mohit/Desktop/director/mcp_server_stdio.py
```
Expected output must contain: `run_task`, `get_status`, `list_sessions`, `get_last_result`

---

## SECTION 2 — Fix healthcheck: database locked (director_kernel FAIL)

**Problem:** `director.py` imports `checkpointer` at module level which opens a SQLite
connection, locking the DB. When `healthcheck.py` imports `director` to run a
health probe, two connections fight over the same lock → FAIL.

**Fix:**
1. Open `/home/mohit/Desktop/director/checkpointer.py`
2. Change the SQLite connection to use `check_same_thread=False` AND
   add `timeout=10` to `sqlite3.connect()` so concurrent readers don't deadlock:
   ```python
   self.conn = sqlite3.connect(self.db_path, check_same_thread=False, timeout=10)
   ```
3. Also wrap `checkpointer.save()` calls inside director.py in a try/except so a
   DB lock never crashes the whole pipeline:
   ```python
   try:
       checkpointer.save(...)
   except Exception:
       pass  # telemetry failure must never kill the mission
   ```
4. Verify: run healthcheck and confirm Critical 2/2 OK:
```bash
/home/mohit/langgraph-env/bin/python /home/mohit/Desktop/director/healthcheck.py
```

---

## SECTION 3 — Fix boss.py: add missing --hitl, --sandbox, --multi flags

**Problem:** WORK_DONE.md claimed these flags exist. They do not.

**Fix:** Add all three flags to `boss.py` `main()` argparse block and wire them:

```python
parser.add_argument("--hitl", action="store_true",
    help="Pause for WebSocket approval on high-risk tasks")
parser.add_argument("--sandbox", action="store_true",
    help="Run execution inside Docker sandbox")
parser.add_argument("--multi", nargs="+", metavar="GOAL",
    help="Run multiple goals in parallel via agent bus")
```

Wire `--hitl`:
- If `args.hitl` is True, set `os.environ["BOSS_HITL"] = "1"` before calling `run()`
- In `hitl_gate.py` the gate already reads this env var pattern — just set it

Wire `--sandbox`:
- Pass `sandbox=args.sandbox` into the `run()` call
- In `director.py` `execute_node`, if `state.get("sandbox")` is True, wrap the
  opencode/codex command via `SandboxExecutor` from `sandbox_executor.py`

Wire `--multi`:
- If `args.multi` is set (list of goals), import `agent_bus.py` and run each goal
  as a parallel `AgentNode` task, collect all results, print them

**Verify:**
```bash
/home/mohit/langgraph-env/bin/python /home/mohit/Desktop/director/boss.py --help
```
Output must show `--hitl`, `--sandbox`, `--multi` in the help text.

---

## SECTION 4 — Fix the "agent stops after one step" problem

**Problem:** When boss.py passes a task to opencode/codex, the agent executes one
step then stops and waits for human input. Even with detailed specs, agents default
to interactive mode.

**Fix: Add completion-promise wrapping to every task sent to opencode.**

In `/home/mohit/Desktop/director/office_spawner.py`, find the `_office_script()`
function for `opencode`. Change the script it generates to wrap the task with a
completion-promise header:

```python
if office_name in {"opencode", "office3"}:
    # Wrap task with explicit completion contract so opencode runs fully autonomous
    autonomous_task = (
        "AUTONOMOUS MODE: Complete the entire task below without stopping or asking "
        "for confirmation. Execute all steps end-to-end. Only stop when ALL of the "
        "following are true:\n"
        "1. Every file mentioned in the task exists and has been written\n"
        "2. Every command in the task has been run and produced output\n"
        "3. You have verified your own output matches the task requirements\n"
        "Do not pause. Do not ask questions. Do not wait for approval.\n\n"
        f"TASK:\n{task}\n\n"
        "DONE CONDITION: Write a file called execution.md in the mission output "
        "directory summarising exactly what you did and confirming completion."
    )
    model_flag = f"--model {shlex.quote(model)}" if model else ""
    return (
        "set -o pipefail; "
        "source ~/.config/boss-system/load-keys.sh 2>/dev/null || true; "
        f"opencode run {model_flag} {flag_text} {shlex.quote(autonomous_task)} "
        f"2>&1 | tee {quoted_log}"
    )
```

Do the same for `codex` office — prepend the same autonomous wrapper to the task.

**Also add a loop-until-done wrapper in `execute_node` in `director.py`:**
After `wait_for_log_result()` returns, check if `execution.md` exists in the mission
folder. If it does NOT exist, re-run the office once more with the same task
(max 1 retry). This catches cases where opencode stopped early.

**Verify:**
```bash
/home/mohit/langgraph-env/bin/python /home/mohit/Desktop/director/boss.py "create a file called autonomy_test.txt with the text hello world"
```
Then check:
```bash
ls /home/mohit/Desktop/director/autonomy_test.txt && cat /home/mohit/Desktop/director/autonomy_test.txt
```
Must exist and contain "hello world".

---

## SECTION 5 — Fix token-costly monitoring: add webhook + Telegram notification

**Problem:** The only way to know Boss is done is to watch it — expensive. Need
push-based notification when a mission completes or gets stuck.

**Fix: Create `notifier.py` and wire it into `director.py`.**

Create `/home/mohit/Desktop/director/notifier.py`:

```python
#!/home/mohit/langgraph-env/bin/python
"""Push notification when Boss mission completes or needs help."""
import os
import json
import urllib.request
import urllib.parse
from datetime import datetime

TELEGRAM_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "")
WEBHOOK_URL = os.getenv("BOSS_WEBHOOK_URL", "")


def _send_telegram(message: str) -> bool:
    if not TELEGRAM_TOKEN or not TELEGRAM_CHAT_ID:
        return False
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    payload = json.dumps({
        "chat_id": TELEGRAM_CHAT_ID,
        "text": message,
        "parse_mode": "Markdown"
    }).encode()
    try:
        req = urllib.request.Request(url, data=payload,
                                     headers={"Content-Type": "application/json"})
        urllib.request.urlopen(req, timeout=5)
        return True
    except Exception:
        return False


def _send_webhook(payload: dict) -> bool:
    if not WEBHOOK_URL:
        return False
    data = json.dumps(payload).encode()
    try:
        req = urllib.request.Request(WEBHOOK_URL, data=data,
                                     headers={"Content-Type": "application/json"})
        urllib.request.urlopen(req, timeout=5)
        return True
    except Exception:
        return False


def notify_done(goal: str, result: str, office: str, mission_id: str) -> None:
    """Fire-and-forget: notify human that a mission completed."""
    ts = datetime.now().strftime("%H:%M:%S")
    short_result = result[:200] + "..." if len(result) > 200 else result
    msg = (
        f"✅ *Boss Mission Done* [{ts}]\n"
        f"*Goal:* {goal[:100]}\n"
        f"*Office:* {office}\n"
        f"*Mission:* `{mission_id}`\n"
        f"*Result:* {short_result}"
    )
    payload = {
        "event": "mission_complete",
        "mission_id": mission_id,
        "goal": goal,
        "office": office,
        "result": result,
        "timestamp": ts
    }
    _send_telegram(msg)
    _send_webhook(payload)


def notify_stuck(goal: str, reason: str, mission_id: str) -> None:
    """Fire-and-forget: notify human that a mission needs attention."""
    ts = datetime.now().strftime("%H:%M:%S")
    msg = (
        f"⚠️ *Boss Needs Help* [{ts}]\n"
        f"*Goal:* {goal[:100]}\n"
        f"*Mission:* `{mission_id}`\n"
        f"*Reason:* {reason[:200]}"
    )
    payload = {
        "event": "mission_stuck",
        "mission_id": mission_id,
        "goal": goal,
        "reason": reason,
        "timestamp": ts
    }
    _send_telegram(msg)
    _send_webhook(payload)
```

**Wire into `director.py`:**

At the top of `director.py` add:
```python
try:
    from notifier import notify_done, notify_stuck
    _NOTIFIER_AVAILABLE = True
except ImportError:
    _NOTIFIER_AVAILABLE = False
```

In the `report_node` function (where the final result is assembled), add at the end:
```python
if _NOTIFIER_AVAILABLE:
    goal = state.get("user_task", "")
    result = state.get("result", "")
    office = state.get("office", "unknown")
    mission_id = state.get("mission_id", "unknown")
    judgment = state.get("judgment", "")
    if judgment == "PASS":
        notify_done(goal, result, office, mission_id)
    else:
        notify_stuck(goal, f"Judgment={judgment}. {result[:200]}", mission_id)
```

**Verify notifier works standalone:**
```bash
/home/mohit/langgraph-env/bin/python /home/mohit/Desktop/director/notifier.py
```
Must import without errors. (Telegram/webhook won't fire unless env vars are set —
that is expected. The module must load cleanly.)

---

## SECTION 6 — Final verification: run everything together

Run ALL of these in sequence and capture every output into `DONE.md`:

```bash
# 1. Healthcheck must be Critical 2/2 OK
/home/mohit/langgraph-env/bin/python /home/mohit/Desktop/director/healthcheck.py

# 2. MCP stdio must return 4 tools
echo '{"jsonrpc":"2.0","method":"tools/list","id":1}' | timeout 5 \
  /home/mohit/langgraph-env/bin/python /home/mohit/Desktop/director/mcp_server_stdio.py

# 3. Checkpointer self-test
/home/mohit/langgraph-env/bin/python /home/mohit/Desktop/director/checkpointer.py

# 4. Notifier imports clean
/home/mohit/langgraph-env/bin/python -c "from notifier import notify_done, notify_stuck; print('PASS')"

# 5. boss.py --help shows all new flags
/home/mohit/langgraph-env/bin/python /home/mohit/Desktop/director/boss.py --help

# 6. End-to-end autonomous task test
/home/mohit/langgraph-env/bin/python /home/mohit/Desktop/director/boss.py \
  "create a file called final_test_output.txt containing the text BOSS_WORKS"

# 7. Confirm the file was created by the agent without human intervention
cat /home/mohit/Desktop/director/final_test_output.txt
```

**All 7 checks must pass.** If any fails, fix it before writing DONE.md.

---

## DONE.md format

Write `/home/mohit/Desktop/director/DONE.md` with this structure:

```markdown
# DONE — Fix + Upgrade Report

## Section 1 — mcp_server_stdio.py syntax fix
[paste actual command output]
Status: PASS / FAIL

## Section 2 — healthcheck database lock fix
[paste actual healthcheck output]
Status: PASS / FAIL

## Section 3 — boss.py missing flags
[paste --help output showing --hitl --sandbox --multi]
Status: PASS / FAIL

## Section 4 — autonomous task completion
[paste output of boss.py run + cat final_test_output.txt]
Status: PASS / FAIL

## Section 5 — notifier.py
[paste import test output]
Status: PASS / FAIL

## Section 6 — final full verification
[paste all 7 command outputs]
Overall: PASS / FAIL

## Conclusion
[state honestly whether all 6 sections passed or which ones need more work]
```
