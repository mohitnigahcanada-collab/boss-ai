"""Repair Runner: one-pass repair for failed missions."""
from pathlib import Path


def build_repair_prompt(mission_path: Path) -> str:
    prompt_parts = ["# Repair Mission\n"]

    for name, path_key in [
        ("Mission", "mission.md"),
        ("Acceptance", "acceptance.md"),
        ("Validation", "validation.md"),
        ("Audit", "audit.md"),
    ]:
        path = mission_path / path_key
        if path.exists():
            prompt_parts.append(f"\n## {name}\n{path.read_text()}")

    prompt_parts.append(
        "\n## Target\n"
        "Fix the issues identified above. This is the only repair pass.\n"
        "Repeat the original task correctly. Do not change unrelated files."
    )

    return "\n".join(prompt_parts)


def run_repair_once(mission_path: Path, original_task: str) -> dict:
    repair_prompt = build_repair_prompt(mission_path)
    repair_path = mission_path / "repair.md"
    repair_path.write_text(repair_prompt)

    return {
        "repair_prompt": repair_prompt,
        "repair_task": repair_prompt,
        "repair_path": str(repair_path),
    }
