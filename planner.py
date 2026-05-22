"""Task planner — breaks complex goals into ordered sub-tasks."""
import re

import model_pool

_COMPLEX_KEYWORDS = (
    "build", "implement", "create a system", "set up",
    "integrate", "design", "develop", "make a",
)


def IS_COMPLEX(task: str) -> bool:
    """Return True if the task looks complex enough to decompose."""
    if len(task) > 80:
        return True
    lower = task.lower()
    return any(kw in lower for kw in _COMPLEX_KEYWORDS)


def decompose(goal: str) -> list[str]:
    """Use model_pool to break a goal into 3-5 ordered sub-tasks."""
    prompt = (
        f"You are a task planner for a software development AI.\n"
        f"Break this goal into 3 to 5 ordered, concrete, executable sub-tasks.\n"
        f"Each sub-task must be one actionable sentence a developer can execute directly.\n"
        f"Output ONLY a numbered list. No explanation, no headers, no preamble.\n\n"
        f"Goal: {goal}"
    )
    try:
        raw = model_pool.generate(
            prompt,
            system="You are a concise task planner. Output only a numbered list.",
        )
    except Exception:
        return [goal]

    tasks = []
    for line in raw.splitlines():
        if re.match(r"^\s*\d+[\.\)]\s+.+", line):
            cleaned = re.sub(r"^\s*\d+[\.\)]\s+", "", line).strip()
            if cleaned:
                tasks.append(cleaned)

    if not tasks:
        return [goal]
    return tasks
