"""Receipt Writer: final evidence package for Boss."""
from pathlib import Path


def write_receipt(mission_path: Path, final_state: dict) -> None:
    files_changed = sorted(str(p.relative_to(mission_path.parent.parent)) for p in mission_path.iterdir() if p.is_file())

    val_content = mission_path / "validation.md"
    validation_text = val_content.read_text() if val_content.exists() else ""

    aud_content = mission_path / "audit.md"
    audit_text = aud_content.read_text() if aud_content.exists() else ""

    res_content = mission_path / "result.md"
    result_text = res_content.read_text() if res_content.exists() else ""

    exec_content = mission_path / "execution.md"
    execution_text = exec_content.read_text()[:500] if exec_content.exists() else ""

    rep_content = mission_path / "repair.md"
    repair_text = rep_content.read_text()[:200] if rep_content.exists() else ""

    judgment = "UNCERTAIN"
    if "Final Judgment: PASS" in result_text:
        judgment = "PASS"
    elif "Final Judgment: FAIL" in result_text:
        judgment = "FAIL"

    original_task = final_state.get("user_task", "unknown")
    mission_id = mission_path.name

    commands_run = [
        f"opencode run --print-logs --pure \"{original_task}\""
    ]

    risks = []
    if "fail" in validation_text.lower():
        risks.append("Validation failed or has failures")
    if "fail" in audit_text.lower():
        risks.append("Audit failed or has blocking issues")
    if judgment == "FAIL":
        risks.append("Final judgment is FAIL")
    if not risks:
        risks.append("No significant risks identified")

    lines = [
        "# Receipt\n",
        f"## Original Task\n{original_task}\n",
        f"\n## Mission ID\n{mission_id}\n",
        f"\n## Files Changed\n",
    ]
    for f in files_changed:
        lines.append(f"- {f}\n")

    lines.append("\n## Commands Run\n")
    for cmd in commands_run:
        lines.append(f"- `{cmd}`\n")

    lines.append("\n## Validation Status\n")
    lines.append(f"```\n{validation_text[:300]}\n```\n")

    lines.append("\n## Audit Status\n")
    lines.append(f"```\n{audit_text[:300]}\n```\n")

    lines.append("\n## Repair Status\n")
    if repair_text:
        lines.append(f"```\n{repair_text}\n```\n")
    else:
        lines.append("No repair pass was needed or attempted.\n")

    lines.append(f"\n## Final Decision\n{judgment}\n")

    lines.append("\n## Remaining Risks\n")
    for r in risks:
        lines.append(f"- {r}\n")

    receipt_path = mission_path / "receipt.md"
    receipt_path.write_text("".join(lines))
