#!/home/mohit/langgraph-env/bin/python
"""Predictive Sandbox / Vision Node for the Boss System."""
import json
import os
import subprocess
from pathlib import Path


_HIGH_RISK_KEYWORDS = ["rm -rf", "delete", "drop", "destroy", "format", "overwrite", "shutdown"]


def vision_node(state: dict) -> dict:
    user_task = state.get("user_task", "")
    mission_path_str = state.get("mission_path_str", "")
    if not mission_path_str:
        return {}
    mission_path = Path(mission_path_str)

    # Write draft.md with a simple textual breakdown
    breakdown_lines = [
        "# Vision Draft — Task Breakdown",
        "",
        f"Task: {user_task}",
        "",
        "Assumed actions:",
    ]
    if "file" in user_task.lower():
        breakdown_lines.append("- Create or modify a file")
    if "npm" in user_task.lower() or "node" in user_task.lower():
        breakdown_lines.append("- Run npm/node commands")
    if "git" in user_task.lower():
        breakdown_lines.append("- Git operations")
    if _is_high_risk(user_task):
        breakdown_lines.append("- **HIGH RISK** operation detected")
    if len(breakdown_lines) == 3:
        breakdown_lines.append("- General task execution")

    (mission_path / "draft.md").write_text("\n".join(breakdown_lines) + "\n")

    # Environment check: npm -v if npm is involved
    env_results = {}
    if "npm" in user_task.lower():
        try:
            r = subprocess.run(
                ["npm", "-v"],
                capture_output=True,
                text=True,
                timeout=5,
            )
            env_results["npm_available"] = r.returncode == 0
            env_results["npm_version"] = r.stdout.strip() if r.returncode == 0 else ""
        except Exception as exc:
            env_results["npm_available"] = False
            env_results["npm_error"] = str(exc)

    # Calculate chance of success
    if _is_high_risk(user_task):
        chance = 10
    else:
        chance = 85

    # Write vision.md
    vision_lines = [
        "# Vision — Predictive Sandbox",
        "",
        f"Task: {user_task}",
        f"Chance of Success: {chance}%",
        "",
        "Environment Checks:",
    ]
    for key, val in env_results.items():
        vision_lines.append(f"- {key}: {val}")
    vision_lines.append("")
    vision_lines.append("Assumed files to be touched:")
    vision_lines.append("- (derived from mission context)")

    (mission_path / "vision.md").write_text("\n".join(vision_lines) + "\n")

    return {"chance_of_success": chance}


def _is_high_risk(task: str) -> bool:
    text = task.lower()
    return any(kw in text for kw in _HIGH_RISK_KEYWORDS)
