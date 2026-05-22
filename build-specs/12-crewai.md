# Spec: CrewAI isolated service + crew_adapter.py + office_spawner update

## What gets built
1. Isolated venv: ~/Desktop/director/.venv-crewai
2. CrewAI installed in that venv
3. ~/Desktop/director/crew_adapter.py — runs a CrewAI crew for a task
4. ~/Desktop/director/crew_runner.py — CLI wrapper used by office_spawner
5. office_spawner.py — add "crew" as 4th office type

---

## Step A: Create .venv-crewai and install CrewAI

```bash
python3 -m venv ~/Desktop/director/.venv-crewai
~/Desktop/director/.venv-crewai/bin/pip install --quiet --upgrade pip
~/Desktop/director/.venv-crewai/bin/pip install --quiet crewai
```

Verify:
```bash
~/Desktop/director/.venv-crewai/bin/python -c "from crewai import Agent, Task, Crew; print('crewai OK')"
```
If fails: try `pip install crewai==0.28.8` (stable pinned version).

---

## Step B: ~/Desktop/director/crew_adapter.py  (NEW)

### Purpose
Thin wrapper: given a task string, create a simple 2-agent CrewAI crew
(Researcher + Coder), run it, return the final output as a string.

### run_crew(task: str, verbose: bool = False) -> str
```python
from crewai import Agent, Task, Crew
import os

def run_crew(task: str, verbose: bool = False) -> str:
    # Load Gemini key from environment (set by load-keys.sh or model_pool logic)
    api_key = os.environ.get("GEMINI_API_KEY", "")
    
    researcher = Agent(
        role="Researcher",
        goal="Analyze the task and provide a detailed plan",
        backstory="Expert analyst who breaks down complex software tasks",
        verbose=verbose,
        allow_delegation=False,
    )
    coder = Agent(
        role="Coder",
        goal="Implement the solution based on the research plan",
        backstory="Senior Python developer who writes clean, working code",
        verbose=verbose,
        allow_delegation=False,
    )
    research_task = Task(
        description=f"Analyze and plan: {task}",
        expected_output="A step-by-step implementation plan",
        agent=researcher,
    )
    code_task = Task(
        description=f"Implement based on the plan: {task}",
        expected_output="Working Python code or shell commands that complete the task",
        agent=coder,
        context=[research_task],
    )
    crew = Crew(agents=[researcher, coder], tasks=[research_task, code_task], verbose=verbose)
    result = crew.kickoff()
    return str(result)
```

### Imports
from crewai import Agent, Task, Crew
import os

---

## Step C: ~/Desktop/director/crew_runner.py  (NEW)

### Purpose
CLI entry point used by office_spawner to run a crew task headlessly.
Writes output to stdout (captured by tee to office log).

```python
#!/usr/bin/env python3
"""CLI: crew_runner.py <task> — runs a CrewAI crew and prints the result."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))

from crew_adapter import run_crew

if __name__ == "__main__":
    task = " ".join(sys.argv[1:]).strip()
    if not task:
        sys.exit("Usage: crew_runner.py <task>")
    print(f"CREW TASK: {task}\n")
    result = run_crew(task, verbose=False)
    print(f"\nCREW RESULT:\n{result}")
    print("\nOFFICE4 RESULT: crew task completed")
```

---

## Step D: Add "crew" office to office_spawner.py

### Find in office_spawner.py:
```python
OFFICE_LOGS = {
    "codex": LOG_DIR / "office1.log",
    "office1": LOG_DIR / "office1.log",
    "agy": LOG_DIR / "office2.log",
    "office2": LOG_DIR / "office2.log",
    "opencode": LOG_DIR / "office3.log",
    "office3": LOG_DIR / "office3.log",
}
```

### Replace with:
```python
OFFICE_LOGS = {
    "codex": LOG_DIR / "office1.log",
    "office1": LOG_DIR / "office1.log",
    "agy": LOG_DIR / "office2.log",
    "office2": LOG_DIR / "office2.log",
    "opencode": LOG_DIR / "office3.log",
    "office3": LOG_DIR / "office3.log",
    "crew": LOG_DIR / "office4.log",
    "office4": LOG_DIR / "office4.log",
}
```

### Find in _office_script function (after the opencode branch):
```python
    raise ValueError(f"Unknown office: {office_name}")
```

### Replace with:
```python
    if office_name in {"crew", "office4"}:
        crew_python = str(DIRECTOR_DIR / ".venv-crewai" / "bin" / "python")
        crew_runner = shlex.quote(str(DIRECTOR_DIR / "crew_runner.py"))
        return (
            "set -o pipefail; "
            "source ~/.config/boss-system/load-keys.sh 2>/dev/null || true; "
            f"{crew_python} {crew_runner} {quoted_task} 2>&1 | tee {quoted_log}"
        )
    raise ValueError(f"Unknown office: {office_name}")
```

### Also add "crew" to model_router.py OFFICES set:
Find: `OFFICES = {"codex", "agy", "opencode", "director"}`
Replace: `OFFICES = {"codex", "agy", "opencode", "director", "crew"}`

---

## Verification

# Syntax checks
~/langgraph-env/bin/python -c "import ast; ast.parse(open('crew_adapter.py').read()); print('crew_adapter syntax OK')"
~/langgraph-env/bin/python -c "import ast; ast.parse(open('crew_runner.py').read()); print('crew_runner syntax OK')"
~/langgraph-env/bin/python -c "import ast; ast.parse(open('office_spawner.py').read()); print('office_spawner syntax OK')"
~/langgraph-env/bin/python -c "import ast; ast.parse(open('model_router.py').read()); print('model_router syntax OK')"

# Imports check
~/langgraph-env/bin/python -c "import office_spawner; print('crew' in office_spawner.OFFICE_LOGS); print('office_spawner PASS')"
