# Spec: ~/Desktop/director/planner.py + ~/Desktop/director/mission_runner.py

## File 1: ~/Desktop/director/planner.py

### Purpose
Uses model_pool to break complex goals into ordered sub-tasks.

### IS_COMPLEX(task: str) -> bool
Returns True if:
  - len(task) > 80
  - OR any of these words in task.lower(): "build", "implement", "create a system",
    "set up", "integrate", "design", "develop", "make a"
Returns False otherwise.

### decompose(goal: str) -> list[str]
1. Build this exact prompt:
   ```
   You are a task planner for a software development AI.
   Break this goal into 3 to 5 ordered, concrete, executable sub-tasks.
   Each sub-task must be one actionable sentence a developer can execute directly.
   Output ONLY a numbered list. No explanation, no headers, no preamble.

   Goal: {goal}
   ```
2. Call model_pool.generate(prompt, system="You are a concise task planner. Output only a numbered list.")
3. Parse the output:
   - Split by lines
   - Keep lines matching r"^\s*\d+[\.\)]\s+.+" (numbered items)
   - Strip the number prefix: re.sub(r"^\s*\d+[\.\)]\s+", "", line).strip()
4. If result list is empty or parse fails: return [goal]
5. Return the cleaned list

### Imports
import re
import model_pool

### Constraints
- No imports from director (avoid circular imports)
- No new dependencies

---

## File 2: ~/Desktop/director/mission_runner.py

### Purpose
Orchestrates multi-step missions: simple goals go direct, complex goals decompose first.

### run_mission(goal: str, verbose: bool = True) -> list[dict]
1. If not planner.IS_COMPLEX(goal):
   - If verbose: print(f"Simple task → direct execution")
   - state = director.run(goal)
   - Return [{"step": 1, "task": goal, "office": state.get("office","?"), "result": state.get("result","")}]

2. Else:
   - If verbose: print(f"Complex goal — decomposing...")
   - sub_tasks = planner.decompose(goal)
   - If verbose: print each sub-task: f"  {i}. {t}"
   - results = []
   - For i, sub_task in enumerate(sub_tasks, 1):
     - If verbose: print(f"\nStep {i}/{len(sub_tasks)}: {sub_task}")
     - state = director.run(sub_task)
     - result_preview = (state.get("result") or "")[:80]
     - If verbose: print(f"  → {result_preview}")
     - results.append({"step": i, "task": sub_task, "office": state.get("office","?"), "result": state.get("result","")})
   - Return results

### Imports
from director import run
import planner

### Constraints
- No new dependencies
- mission_runner imports from director and planner — that's all

---

## Verification (run both checks)

# Check 1: planner
~/langgraph-env/bin/python -c "
import planner
print('IS_COMPLEX short:', planner.IS_COMPLEX('echo hello'))
print('IS_COMPLEX long:', planner.IS_COMPLEX('Build a REST API with user auth and JWT tokens'))
tasks = planner.decompose('Build a Python CLI tool that reads a CSV and outputs JSON')
print(f'Decomposed into {len(tasks)} tasks:')
for i,t in enumerate(tasks,1): print(f'  {i}. {t}')
assert len(tasks) >= 1
print('planner PASS')
"

# Check 2: mission_runner import
~/langgraph-env/bin/python -c "import mission_runner; print('mission_runner import OK')"
