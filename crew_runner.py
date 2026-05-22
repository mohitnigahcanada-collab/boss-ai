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
