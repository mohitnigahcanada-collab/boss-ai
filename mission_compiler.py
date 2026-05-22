"""Mission Compiler
Creates mission folders and writes required mission files.
Supports simple task detection, expanded mission folder (13 files),
task board state, and handoff prompt building.
"""
import json as _json
import re
from datetime import datetime, timezone
from pathlib import Path

MISSIONS_ROOT = Path(__file__).resolve().parent / "boss-system" / "missions"
_SAFE_SHELL_CMDS = {"echo", "pwd", "ls", "date", "whoami", "cat", "head", "tail", "wc", "df", "uptime"}


def is_simple_task(task: str) -> bool:
    parts = task.strip().split()
    return bool(parts and parts[0] in _SAFE_SHELL_CMDS)


def _slugify(text: str) -> str:
    words = re.findall(r"[A-Za-z0-9]+", text.lower())[:5]
    return "-".join(words) or "task"


def create_mission(task: str) -> dict:
    """Create a mission folder with all required gates files.
    Returns dict with keys: mission_id, path (Path), mission_file (Path).
    """
    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    slug = _slugify(task)[:20]
    mission_id = f"{timestamp}-{slug}"
    mission_path = MISSIONS_ROOT / mission_id
    mission_path.mkdir(parents=True, exist_ok=True)

    files = {
        "mission.md": (
            f"# Mission\n\nUser task:\n\n```\n{task}\n```\n\n"
            f"Output directory: {mission_path}\n"
            "Place output files in the output directory.\n"
        ),
        "acceptance.md": "# Acceptance\n\n- [ ] Task completed successfully\n- [ ] Expected outputs verified\n- [ ] No regressions introduced\n",
        "plan.md": "# Plan\n\n",
        "research.md": "# Research\n\n",
        "design_review.md": "# Design Review\n\nDecision: UNCERTAIN\n\nChecks:\n- mission_present: pass\n- acceptance_testable: pass\n- expected_outputs_explicit: uncertain\n- risky_actions_identified: uncertain\n\nBlocking Issues:\n- (pending review)\n",
        "execution.md": "# Execution\n\n",
        "validation.md": "# Validation\n\nDecision: UNCERTAIN\n\n",
        "audit.md": "# Audit\n\nDecision: UNCERTAIN\n\n",
        "repair.md": "# Repair\n\n",
        "result.md": "# Result\n\nFinal Judgment: UNCERTAIN\n\n",
        "receipt.md": "# Receipt\n\n",
    }
    for name, content in files.items():
        (mission_path / name).write_text(content)

    scores = {
        "mission_id": mission_id,
        "task_type": "serious" if not is_simple_task(task) else "simple",
        "executor": "opencode",
        "reviewers": [],
        "builderbrain_used": False,
        "brave_used": False,
        "design_review": "uncertain",
        "validation": "uncertain",
        "audit": "uncertain",
        "final_judgment": "uncertain",
        "retry_used": False,
        "issues_found": 0,
        "useful_reviewers": [],
        "future_hint": "",
    }
    (mission_path / "scores.json").write_text(_json.dumps(scores, indent=2))
    (mission_path / "state.json").write_text("# state: new\n")

    return {"mission_id": mission_id, "path": mission_path, "mission_file": mission_path / "mission.md"}


def write_task_board_state(mission_path: Path, state: str, **fields) -> None:
    path = mission_path / "state.json"
    lines = [f"# state: {state}"]
    for k, v in fields.items():
        lines.append(f"# {k}: {v}")
    path.write_text("\n".join(lines) + "\n")


def build_handoff_prompt(mission_path: Path) -> str:
    return (
        f"Read mission.md and acceptance.md at:\n{mission_path}\n\n"
        f"Complete exactly the mission.\n"
        f"Place output files inside the mission folder: {mission_path}\n"
        f"Write execution notes to:\n{mission_path / 'execution.md'}"
    )
