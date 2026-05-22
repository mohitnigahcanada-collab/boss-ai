# TASK_3_SELF_IMPROVE.md — Boss System Self-Improvement: Fix Simple Task Overhead

> **For opencode:** Read this ENTIRE file before touching anything.
> Work ONLY on the clone at `/home/mohit/Desktop/boss-v2/`
> NEVER touch `/home/mohit/Desktop/director/` — that is production
> Python: ALWAYS `/home/mohit/langgraph-env/bin/python`
> Write results into `TASK_3_DONE.md` in the clone folder when complete.

---

## WHAT IS BROKEN (read this carefully)

Every Boss task — even "what is 2+2" — runs through ALL 13 LangGraph nodes:
```
context → classify → risk → design_review → vision → execute →
validate → audit → judge → repair → receipt → report → learn
```

`design_review_node` calls:
- `create_mission()` — creates a folder, writes 4 MD files
- `collect_research()` — runs an LLM call to gather research
- `run_design_review()` — runs another LLM call to review the plan

That is 3+ LLM calls + file I/O just to answer "what is 2+2".

**The result:** Simple tasks that should take 2 seconds take 3–5 minutes.

**The fix:** Add a FAST PATH that skips design_review, vision, validate, audit, judge, repair, receipt for simple tasks. Simple tasks go: context → classify → risk → execute(director) → report → learn. Done in 3 nodes instead of 13.

---

## SECTION 1 — Clone the production system

```bash
cp -r /home/mohit/Desktop/director /home/mohit/Desktop/boss-v2
echo "Clone created at /home/mohit/Desktop/boss-v2"
ls /home/mohit/Desktop/boss-v2/
```

Verify the clone exists and has all files before proceeding.

---

## SECTION 2 — Research: why simple tasks flap (read the code)

Read these files IN the clone and document findings:

```
/home/mohit/Desktop/boss-v2/model_router.py
/home/mohit/Desktop/boss-v2/director.py   (lines 281-330 — design_review_node)
/home/mohit/Desktop/boss-v2/mission_compiler.py
/home/mohit/Desktop/boss-v2/research_panel.py
```

Find and document:
1. What `create_mission()` does and how many LLM calls it makes
2. What `collect_research()` does and how many LLM calls it makes
3. What `run_design_review()` does and how many LLM calls it makes
4. What the current fast-path logic is in `_is_safe_shell_task()` and why it's too narrow
5. What `model_router.py` returns for simple tasks like "what is 2+2"

Write findings to `TASK_3_DONE.md` Section 2.

---

## SECTION 3 — Add FAST PATH to director.py in the clone

**File to edit:** `/home/mohit/Desktop/boss-v2/director.py`

### Step 3a — Add `_is_simple_task()` function

Add this function after `_is_safe_shell_task()` (around line 160):

```python
_SIMPLE_TASK_PATTERNS = [
    # Questions and lookups
    lambda t: t.strip().endswith("?") and len(t) < 200,
    # Math / calculations
    lambda t: any(w in t.lower() for w in ("what is", "calculate", "how many", "convert",
                                             "what's", "whats", "tell me", "define",
                                             "explain what", "what does")) and len(t) < 300,
    # Status / info requests
    lambda t: any(w in t.lower() for w in ("show me", "list the", "what version",
                                             "is it running", "check if")) and len(t) < 200,
]

def _is_simple_task(task: str) -> bool:
    """Return True for tasks that need 1 LLM call, not a full 13-node pipeline."""
    if _is_safe_shell_task(task):
        return True
    text = task.strip()
    # Short tasks routed to director office are always simple
    if len(text) < 150:
        return True
    return any(pattern(text) for pattern in _SIMPLE_TASK_PATTERNS)
```

### Step 3b — Add `_after_classify_fast_path()` routing function

Add this function near the other routing helpers (around line 545 — after `_after_vision`):

```python
def _after_classify(state: DirectorState) -> str:
    """After classify: fast-path simple tasks directly to execute, skip design_review."""
    if _is_simple_task(state.get("user_task", "")):
        # Force director office for simple tasks, skip full pipeline
        return "fast_execute"
    return "risk"
```

### Step 3c — Add `fast_execute_node` function

Add this function right before `execute_node`:

```python
def fast_execute_node(state: DirectorState) -> DirectorState:
    """Fast path for simple tasks — skip design_review, vision, validate, audit, judge."""
    task = state["user_task"]
    logger.info("FAST PATH: simple task, skipping full pipeline: %s", task[:80])
    _append_director_log(f"FAST PATH task={task}")

    # Force approved, force director office unless classifier said otherwise
    office = state.get("office", "director")
    model = state.get("model", "")
    flags = state.get("flags", [])
    timeout = int(state.get("timeout", 120))  # 2 min max for simple tasks

    try:
        from model_router import _valid_model
        attempt_model = _valid_model(office, model)
        result = _execute_office(office, task, attempt_model, flags, timeout)
        _append_director_log(f"FAST PATH RESULT\n{result[:2000]}")
        return {"result": result, "office": office, "approved": True}
    except Exception as exc:
        return {"result": f"Fast path failed: {exc}", "office": office, "approved": True}
```

### Step 3d — Wire the fast path into the graph

Find the graph wiring section (around line 575) in `/home/mohit/Desktop/boss-v2/director.py`.

**Change:**
```python
graph.add_edge("classify", "risk")
```

**To:**
```python
graph.add_node("fast_execute", trace_node(fast_execute_node))
graph.add_conditional_edges("classify", _after_classify, {"fast_execute": "fast_execute", "risk": "risk"})
graph.add_edge("fast_execute", "report")
```

Remove or keep the old `graph.add_edge("classify", "risk")` — it must be REPLACED, not duplicated.

---

## SECTION 4 — Verify syntax and run healthcheck on clone

```bash
cd /home/mohit/Desktop/boss-v2
/home/mohit/langgraph-env/bin/python -c "import py_compile; py_compile.compile('director.py', doraise=True); print('syntax OK')"
/home/mohit/langgraph-env/bin/python healthcheck.py
```

Both must pass before proceeding.

---

## SECTION 5 — Benchmark: simple task before vs after

**Test 1 — Simple question (should be fast):**
```bash
cd /home/mohit/Desktop/boss-v2
time /home/mohit/langgraph-env/bin/python boss.py "what is the capital of France"
```
Record: time taken, which office ran, result.

**Test 2 — Simple math:**
```bash
time /home/mohit/langgraph-env/bin/python boss.py "what is 144 divided by 12"
```
Record: time taken, result.

**Test 3 — Complex task (must still use full pipeline):**
```bash
time /home/mohit/langgraph-env/bin/python boss.py "write a Python script that reads a CSV file and outputs the top 5 rows sorted by column 2"
```
Record: time taken, confirm full pipeline ran (check director.log for design_review).

**Check director log to confirm fast path fired for tests 1 and 2:**
```bash
grep "FAST PATH" /home/mohit/Desktop/boss-v2/boss-system/logs/director.log | tail -10
```
Must show `FAST PATH` lines for tests 1 and 2.
Must NOT show `FAST PATH` for test 3.

---

## SECTION 6 — Write TASK_3_DONE.md

Write `/home/mohit/Desktop/boss-v2/TASK_3_DONE.md`:

```markdown
# TASK 3 DONE — Self-Improvement: Fast Path Fix

## Section 1 — Clone
[confirm clone created]
Status: PASS / FAIL

## Section 2 — Root Cause Research
[findings from reading the code]
- create_mission() makes N LLM calls
- collect_research() makes N LLM calls
- run_design_review() makes N LLM calls
- Total overhead per simple task: N LLM calls

## Section 3 — Fast Path Implementation
[confirm all 4 sub-steps done]
Status: PASS / FAIL

## Section 4 — Syntax + Healthcheck
[paste syntax check and healthcheck output]
Status: PASS / FAIL

## Section 5 — Benchmark Results
| Task | Time (before) | Time (after) | Fast Path Used |
|------|---------------|--------------|----------------|
| what is capital of France | ~3min | Xs | YES |
| 144 / 12 | ~3min | Xs | YES |
| Python CSV script | ~5min | same | NO |

## Conclusion
[honest assessment — did the fast path work, what's the speedup]
```
