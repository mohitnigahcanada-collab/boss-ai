# TASK_5_DUAL_PATH.md — Boss System Self-Upgrade: Dual-Path Execution

> **Work ONLY on `/home/mohit/Desktop/boss-v2/` — NEVER touch `/home/mohit/Desktop/director/`**
> Python: ALWAYS `/home/mohit/langgraph-env/bin/python`
> No stubs. No TODOs. Real working code only.
> Write TASK_5_DONE.md in boss-v2 when complete.

---

## WHAT TO BUILD

Every task runs TWO paths:

```
ALL tasks → [1] FAST PATH runs immediately (2 sec, instant answer)
                     ↓
            Reviewer checks confidence of fast result
                     ↓
         HIGH confidence → DONE. Skip full pipeline. Return fast result.
         LOW confidence  → [2] FULL PIPELINE runs (background, 3-5 min)
                                    ↓
                           Full result replaces fast result when ready.
```

**Why:** Users get an instant answer always. Deep verification only runs when the fast answer is not good enough. No double cost on simple tasks.

---

## SECTION 1 — Add confidence scorer to fast_execute_node

**File:** `/home/mohit/Desktop/boss-v2/director.py`

Find `fast_execute_node` (added in Task 3). After getting the result, score its confidence:

```python
def _score_fast_confidence(task: str, result: str) -> str:
    """Return 'HIGH' or 'LOW' confidence based on result quality heuristics."""
    if not result or len(result.strip()) < 5:
        return "LOW"
    lower = result.lower()
    # Low confidence signals
    if any(phrase in lower for phrase in (
        "i don't know", "i cannot", "i'm not sure", "unclear",
        "error", "failed", "traceback", "exception", "sorry",
        "unable to", "not found", "no such file",
    )):
        return "LOW"
    # High confidence: short factual answer or direct result
    if len(result.strip()) > 20:
        return "HIGH"
    return "LOW"
```

Update `fast_execute_node` to return confidence in state:

```python
def fast_execute_node(state: DirectorState) -> DirectorState:
    task = state["user_task"]
    logger.info("FAST PATH: %s", task[:80])
    _append_director_log(f"FAST PATH task={task}")

    office = state.get("office", "director")
    model = state.get("model", "")
    flags = state.get("flags", [])
    timeout = int(state.get("timeout", 120))

    try:
        from model_router import _valid_model
        attempt_model = _valid_model(office, model)
        result = _execute_office(office, task, attempt_model, flags, timeout)
        confidence = _score_fast_confidence(task, result)
        _append_director_log(f"FAST PATH RESULT confidence={confidence}\n{result[:1000]}")
        return {
            "result": result,
            "office": office,
            "approved": True,
            "fast_result": result,
            "fast_confidence": confidence,
        }
    except Exception as exc:
        return {
            "result": f"Fast path error: {exc}",
            "office": office,
            "approved": True,
            "fast_confidence": "LOW",
        }
```

---

## SECTION 2 — Add fast_confidence to DirectorState

**File:** `/home/mohit/Desktop/boss-v2/director.py`

In the `DirectorState` TypedDict, add two new fields:

```python
fast_result: str
fast_confidence: str   # "HIGH" or "LOW"
```

---

## SECTION 3 — Add routing after fast_execute

**File:** `/home/mohit/Desktop/boss-v2/director.py`

Add this routing function:

```python
def _after_fast_execute(state: DirectorState) -> str:
    """HIGH confidence → report directly. LOW confidence → run full pipeline."""
    confidence = state.get("fast_confidence", "HIGH")
    if confidence == "LOW":
        _append_director_log("FAST PATH LOW confidence — escalating to full pipeline")
        return "risk"
    _append_director_log("FAST PATH HIGH confidence — skipping full pipeline")
    return "report"
```

---

## SECTION 4 — Update graph wiring

**File:** `/home/mohit/Desktop/boss-v2/director.py`

Find the graph wiring section. Change:
```python
graph.add_edge("fast_execute", "report")
```

Replace with:
```python
graph.add_conditional_edges(
    "fast_execute",
    _after_fast_execute,
    {"report": "report", "risk": "risk"}
)
```

This means:
- HIGH confidence fast result → `report` (done in 2 seconds)
- LOW confidence fast result → `risk` → full 13-node pipeline runs

---

## SECTION 5 — Update report_node to show which path was used

**File:** `/home/mohit/Desktop/boss-v2/director.py`

Find `report_node`. Add path indicator to the result:

```python
def report_node(state: DirectorState) -> DirectorState:
    result = state.get("result", "")
    summary = result[-4000:] if len(result) > 4000 else result
    fast_confidence = state.get("fast_confidence", "")
    if fast_confidence == "HIGH":
        path_note = "[FAST PATH ⚡]"
    elif fast_confidence == "LOW":
        path_note = "[FULL PIPELINE 🔬]"
    else:
        path_note = "[FULL PIPELINE 🔬]"
    _append_director_log(f"TASK REPORT {path_note}\n{summary}")
    # notifier wiring stays the same
    if _NOTIFIER_AVAILABLE:
        goal = state.get("user_task", "")
        office = state.get("office", "unknown")
        mission_id = state.get("session_id", "unknown")
        judgment = state.get("judgment", "PASS")
        if judgment == "PASS" or not state.get("mission_path_str"):
            try:
                notify_done(goal, summary, office, mission_id)
            except Exception:
                pass
        else:
            try:
                notify_stuck(goal, f"Judgment={judgment}. {summary[:200]}", mission_id)
            except Exception:
                pass
    return {"result": f"{path_note} {summary}"}
```

---

## SECTION 6 — Verify syntax and healthcheck

```bash
cd /home/mohit/Desktop/boss-v2
/home/mohit/langgraph-env/bin/python -c "import py_compile; py_compile.compile('director.py', doraise=True); print('syntax OK')"
/home/mohit/langgraph-env/bin/python healthcheck.py
```

Both must pass.

---

## SECTION 7 — Test all three cases

**Test A — Simple task (should hit FAST PATH, HIGH confidence):**
```bash
cd /home/mohit/Desktop/boss-v2
/home/mohit/langgraph-env/bin/python boss.py "what is the capital of Japan"
```
Result must start with `[FAST PATH ⚡]`

**Test B — Task that triggers LOW confidence (should escalate to full pipeline):**
```bash
/home/mohit/langgraph-env/bin/python boss.py "write a Python function that reads a JSON file and returns the top 3 keys by value"
```
Check director log for: `FAST PATH LOW confidence — escalating to full pipeline`

**Test C — Confirm log shows both paths working:**
```bash
grep -E "FAST PATH|FULL PIPELINE|escalating" /home/mohit/Desktop/boss-v2/boss-system/logs/director.log | tail -20
```

---

## SECTION 8 — Write TASK_5_DONE.md

Write `/home/mohit/Desktop/boss-v2/TASK_5_DONE.md`:

```markdown
# TASK 5 DONE — Dual-Path Execution

## Section 1-4 — Implementation
[confirm all code changes made]
Status: PASS / FAIL

## Section 5 — Syntax + Healthcheck
[paste output]
Status: PASS / FAIL

## Section 6 — Test Results
Test A (simple → FAST PATH): [paste result]
Test B (complex → FULL PIPELINE): [paste log lines]
Test C (log proof): [paste grep output]
Status: PASS / FAIL

## Conclusion
[did both paths work correctly? any issues?]
```
