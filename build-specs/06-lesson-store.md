# Spec: ~/Desktop/director/lesson_store.py + minimal edit to director.py

---

## File 1: ~/Desktop/director/lesson_store.py  (NEW)

### Storage
LESSONS_FILE = ~/Desktop/director/boss-system/lessons/lessons.jsonl
One JSON object per line (JSON Lines format).

### Functions

#### save(task, office, model, success, elapsed_secs, result_preview="")
- LESSONS_FILE.parent.mkdir(parents=True, exist_ok=True)
- Append one line to LESSONS_FILE:
  json.dumps({
      "ts": datetime.now().isoformat(timespec="seconds"),
      "task": task,
      "office": office,
      "model": model,
      "success": bool(success),
      "elapsed": float(elapsed_secs),
      "result_preview": str(result_preview)[:200]
  }) + "\n"

#### get_all() -> list[dict]
- If LESSONS_FILE missing: return []
- Read file, split by lines, json.loads each non-empty line
- Skip malformed lines (catch json.JSONDecodeError)
- Return list

#### success_rate(office: str) -> float | None
- entries = [l for l in get_all() if l.get("office") == office]
- If not entries: return None
- Return sum(1 for l in entries if l.get("success")) / len(entries)

#### summary() -> dict
- all_lessons = get_all()
- offices = set(l.get("office","?") for l in all_lessons)
- by_office = {}
- For each office:
    entries = [l for l in all_lessons if l.get("office") == office]
    rate = success_rate(office)
    by_office[office] = {"total": len(entries), "success_rate": rate}
- Return {"total": len(all_lessons), "by_office": by_office}

### Imports
import json, datetime
from pathlib import Path

---

## File 2: Minimal edit to ~/Desktop/director/director.py

### ONLY change: learn_node function

Find this EXACT block in director.py:
```python
def learn_node(state: DirectorState) -> DirectorState:
    result = state.get("result", "")
    worked = "Director graph completed through report_node."
    failed = "" if state.get("approved", False) else "Execution paused for approval."
    lesson = save_lesson(state["user_task"], result, worked, failed)
    return {"lesson": lesson}
```

Replace it with EXACTLY this:
```python
def learn_node(state: DirectorState) -> DirectorState:
    result = state.get("result", "")
    worked = "Director graph completed through report_node."
    failed = "" if state.get("approved", False) else "Execution paused for approval."
    lesson = save_lesson(state["user_task"], result, worked, failed)
    try:
        import lesson_store
        success = bool(result) and not result.lower().startswith("error")
        lesson_store.save(
            task=state["user_task"],
            office=state.get("office", "unknown"),
            model=state.get("model", ""),
            success=success,
            elapsed_secs=0.0,
            result_preview=result,
        )
    except Exception:
        pass  # lesson store must never crash the director
    return {"lesson": lesson}
```

### Do NOT change any other line in director.py.

---

## Verification

# Test lesson_store standalone
~/langgraph-env/bin/python -c "
import lesson_store
lesson_store.save('echo test', 'director', 'none', True, 0.3, 'hello')
lesson_store.save('complex task', 'opencode', '', False, 45.0, 'error: timeout')
all_l = lesson_store.get_all()
assert len(all_l) >= 2, f'Expected >=2 lessons, got {len(all_l)}'
rate = lesson_store.success_rate('director')
assert rate is not None
print('director success_rate:', rate)
print(lesson_store.summary())
print('lesson_store PASS')
"

# Test director.py still imports
~/langgraph-env/bin/python -c "import director; print('director import OK')"
