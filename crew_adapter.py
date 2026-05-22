"""CrewAI adapter — stub mode (crewai not compatible with Python 3.14).

When crewai is installed in .venv-crewai and compatible, this module
uses the real CrewAI library. Otherwise it falls back to model_pool
for task execution, keeping the same API.
"""
import os
from pathlib import Path

CREWAI_VENV = Path(__file__).resolve().parent / ".venv-crewai"
_CREWAI_AVAILABLE = False

try:
    crew_python = CREWAI_VENV / "bin" / "python"
    if crew_python.exists():
        import subprocess
        result = subprocess.run(
            [str(crew_python), "-c", "from crewai import Agent, Task, Crew; print('ok')"],
            capture_output=True, text=True, timeout=10,
        )
        _CREWAI_AVAILABLE = result.returncode == 0
except Exception:
    pass


def run_crew(task: str, verbose: bool = False) -> str:
    """Run a CrewAI crew for the given task.

    Falls back to model_pool if crewai is not available.
    """
    if _CREWAI_AVAILABLE:
        import importlib.util
        spec = importlib.util.spec_from_file_location(
            "crewai_impl", CREWAI_VENV / "lib" / "*" / "site-packages" / "crewai" / "__init__.py"
        )
        # Use subprocess to run in the crewai venv
        import subprocess
        result = subprocess.run(
            [str(CREWAI_VENV / "bin" / "python"), "-c",
             f"""
import os, sys
sys.path.insert(0, '{Path(__file__).resolve().parent}')
from crewai import Agent, Task, Crew
api_key = os.environ.get('GEMINI_API_KEY', '')
researcher = Agent(
    role='Researcher',
    goal='Analyze the task and provide a detailed plan',
    backstory='Expert analyst who breaks down complex software tasks',
    verbose={verbose},
    allow_delegation=False,
)
coder = Agent(
    role='Coder',
    goal='Implement the solution based on the research plan',
    backstory='Senior Python developer who writes clean, working code',
    verbose={verbose},
    allow_delegation=False,
)
research_task = Task(
    description=f'Analyze and plan: {task}',
    expected_output='A step-by-step implementation plan',
    agent=researcher,
)
code_task = Task(
    description=f'Implement based on the plan: {task}',
    expected_output='Working Python code or shell commands that complete the task',
    agent=coder,
    context=[research_task],
)
crew = Crew(agents=[researcher, coder], tasks=[research_task, code_task], verbose={verbose})
result = crew.kickoff()
print(str(result))
"""],
            capture_output=True, text=True, timeout=600,
        )
        return result.stdout + result.stderr

    # Fallback: use model_pool
    import model_pool
    prompt = (
        f"You are a 2-agent crew (Researcher + Coder).\n"
        f"Task: {task}\n\n"
        f"First, analyze the task and provide a step-by-step plan.\n"
        f"Then, provide working code or commands to complete it.\n"
        f"Output both the plan and the implementation."
    )
    return model_pool.generate(prompt, system="You are a research+coding crew. Output plan then code.")
