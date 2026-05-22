"""Self-Upgrade Loop — runs Phase 2, generates Phase 3, runs Phase 3."""
import subprocess
import sys
from pathlib import Path

import model_pool

DIRECTOR_DIR = Path(__file__).resolve().parent
PYTHON = sys.executable


def generate_phase3_tasks() -> str:
    """Ask model_pool to generate TASKS_PHASE3.md content."""
    prompt = (
        "You are a software architect for the Boss System — a local AI OS at ~/Desktop/director/.\n\n"
        "Already built:\n"
        "- director.py (LangGraph kernel), boss.py (CLI), model_router.py, model_pool.py\n"
        "- office_spawner.py (3 offices: director/opencode/agy + crew office planned)\n"
        "- selfbuild.py, planner.py, mission_runner.py, lesson_store.py, router_weights.py\n"
        "- boss_stream.py (streaming), dashboard.py (web UI :9000), boss_api.py (HTTP API :8001)\n"
        "- watchdog.py, healthcheck.py, langflow_service.py, crew_adapter.py\n\n"
        "Generate a TASKS_PHASE3.md self-build queue.\n"
        "Write 4-6 new \"- [ ] Create ~/Desktop/director/<file>.py: <spec>\" items.\n"
        "Each spec must be ONE sentence describing a complete, buildable Python module.\n"
        "Focus on: monitoring, self-reporting, auto-testing, and making the system more autonomous.\n"
        "Output ONLY the markdown task list. No explanation. Start with \"# Self-Build Queue — Phase 3\\n\""
    )
    return model_pool.generate(prompt, system="You are a concise architect. Output only markdown.")


def run_phase(tasks_file: str, phase_name: str) -> dict:
    """Run a TASKS file through selfbuild and parse the result."""
    result = subprocess.run(
        [PYTHON, "selfbuild.py", "--tasks", tasks_file],
        cwd=DIRECTOR_DIR,
        capture_output=True,
        text=True,
        timeout=600,
    )
    output = result.stdout[-2000:]
    completed = 0
    total = 0
    for line in output.splitlines():
        if "DONE —" in line:
            parts = line.split("DONE —", 1)[1]
            try:
                total = int(parts.split("tasks")[0].strip())
                completed = int(parts.split("completed")[0].strip().split(",")[1].strip())
            except (ValueError, IndexError):
                pass
    return {
        "phase": phase_name,
        "returncode": result.returncode,
        "output": output,
        "completed": completed,
        "total": total,
    }


def main() -> None:
    print("=== Boss System Self-Upgrade ===\n")

    print("Phase 2: running TASKS_PHASE2.md through selfbuild...")
    r2 = run_phase("TASKS_PHASE2.md", "phase2")
    print(f"  → {r2['completed']}/{r2['total']} tasks completed")

    print("\nGenerating Phase 3 task queue via model_pool...")
    phase3_content = generate_phase3_tasks()
    (DIRECTOR_DIR / "TASKS_PHASE3.md").write_text(phase3_content, encoding="utf-8")
    print(f"  → TASKS_PHASE3.md written ({len(phase3_content)} chars)")

    print("\nPhase 3: running TASKS_PHASE3.md through selfbuild...")
    r3 = run_phase("TASKS_PHASE3.md", "phase3")
    print(f"  → {r3['completed']}/{r3['total']} tasks completed")

    print("\n=== Self-Upgrade Complete ===")
    print(f"Phase 2: {r2['completed']}/{r2['total']} | Phase 3: {r3['completed']}/{r3['total']}")


if __name__ == "__main__":
    main()
