# Spec: Final Acceptance Test — confirm 100% god-level

## What this is
Not a file to build. A verification script that confirms every part of the
Boss System works end-to-end. Run this LAST, after all other steps complete.

## Run
~/langgraph-env/bin/python ~/Desktop/director/final_test.py

---

## File: ~/Desktop/director/final_test.py  (NEW)

### Run these checks in sequence, print PASS/FAIL for each

#### Check 1: core imports
```python
import director, boss, model_router, model_pool, office_spawner
import selfbuild, planner, mission_runner, lesson_store, router_weights
import capabilities, dashboard, boss_api, boss_stream
import watchdog, healthcheck, self_upgrade
print("[1] PASS: all modules import")
```
Any ImportError → print which module failed, mark FAIL.

#### Check 2: boss.py echo task
```python
from director import run
state = run("echo final_test_PASS")
assert "final_test_PASS" in state.get("result",""), f"Got: {state.get('result')}"
print("[2] PASS: director.run echo works")
```

#### Check 3: model_pool generates
```python
import model_pool
r = model_pool.generate("say the word MODELOK and nothing else")
assert r.strip(), "Empty response"
print(f"[3] PASS: model_pool → {r[:60].strip()}")
```
Wrap in try/except with 20s threading timeout.

#### Check 4: planner decomposes
```python
import planner
tasks = planner.decompose("Build a Python REST API with authentication")
assert len(tasks) >= 2
print(f"[4] PASS: planner decomposed into {len(tasks)} tasks")
```

#### Check 5: lesson_store saves + reads
```python
import lesson_store
lesson_store.save("final_test", "director", "none", True, 0.1, "ok")
data = lesson_store.get_all()
assert len(data) >= 1
print(f"[5] PASS: lesson_store has {len(data)} lessons")
```

#### Check 6: router_weights runs
```python
import router_weights
r = router_weights.adjusted_route("echo test routing")
assert r["office"] in {"director","opencode","agy","codex","crew"}
print(f"[6] PASS: router_weights route={r['office']}")
```

#### Check 7: TASKS_PHASE2.md exists + selfbuild --tasks works
```python
from pathlib import Path
assert Path("TASKS_PHASE2.md").exists(), "TASKS_PHASE2.md missing"
import subprocess, sys
r = subprocess.run([sys.executable, "selfbuild.py", "--tasks", "TASKS_PHASE2.md", "--status"],
    capture_output=True, text=True, cwd=Path(__file__).parent)
assert r.returncode == 0
print(f"[7] PASS: selfbuild --tasks: {r.stdout.strip()}")
```

#### Check 8: capabilities.health() runs
```python
import capabilities
h = capabilities.health()
assert isinstance(h, dict)
print(f"[8] PASS: capabilities.health keys: {list(h.keys())}")
```

#### Check 9: office_spawner has crew office
```python
import office_spawner
assert "crew" in office_spawner.OFFICE_LOGS, "crew office missing from OFFICE_LOGS"
print("[9] PASS: crew office registered")
```

#### Check 10: langflow_service + crew_adapter syntax
```python
import ast
for f in ["langflow_service.py","crew_adapter.py","crew_runner.py","watchdog.py",
          "boss_api.py","boss_stream.py","self_upgrade.py","final_test.py"]:
    ast.parse(open(f).read())
print("[10] PASS: all new files syntax OK")
```

### Summary
```python
# After all checks:
passed = <count of passed>
total  = 10
print(f"\n{'='*40}")
print(f"FINAL: {passed}/{total} checks PASSING")
if passed == total:
    print("BOSS SYSTEM 100% OPERATIONAL")
else:
    print(f"{total-passed} check(s) failed — review above")
    sys.exit(1)
```

---

## Verification
cd ~/Desktop/director
~/langgraph-env/bin/python final_test.py
# Must print "BOSS SYSTEM 100% OPERATIONAL"
# All 10 checks must show PASS
