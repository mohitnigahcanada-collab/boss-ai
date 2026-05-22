"""Mission runner — orchestrates multi-step missions."""
from director import run
import planner


def run_mission(
    goal: str,
    verbose: bool = True,
    client: str = "",
    preferred_office: str = "",
) -> list[dict]:
    """Run a mission: simple goals direct, complex goals decomposed."""
    if not planner.IS_COMPLEX(goal):
        if verbose:
            print("Simple task → direct execution")
        state = run(goal, client=client, preferred_office=preferred_office)
        return [{
            "step": 1,
            "task": goal,
            "office": state.get("office", "?"),
            "result": state.get("result", ""),
        }]

    if verbose:
        print("Complex goal — decomposing...")
    sub_tasks = planner.decompose(goal)
    if verbose:
        for i, t in enumerate(sub_tasks, 1):
            print(f"  {i}. {t}")

    results = []
    for i, sub_task in enumerate(sub_tasks, 1):
        if verbose:
            print(f"\nStep {i}/{len(sub_tasks)}: {sub_task}")
        state = run(sub_task, client=client, preferred_office=preferred_office)
        result_preview = (state.get("result") or "")[:80]
        if verbose:
            print(f"  → {result_preview}")
        results.append({
            "step": i,
            "task": sub_task,
            "office": state.get("office", "?"),
            "result": state.get("result", ""),
        })
    return results
