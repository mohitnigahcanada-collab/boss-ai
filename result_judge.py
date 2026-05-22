"""Result Judge
Decides PASS/FAIL/UNCERTAIN based on design review, validation, audit, and scores.
Upgraded from single-pass string match to multi-gate weighted judgment.
"""
import json
from pathlib import Path


def judge(mission_path: Path) -> str:
    design_review_path = mission_path / "design_review.md"
    dr_decision = "UNCERTAIN"
    if design_review_path.exists():
        content = design_review_path.read_text().lower()
        if "decision: pass" in content:
            dr_decision = "PASS"
        elif "decision: fail" in content:
            dr_decision = "FAIL"

    validation_path = mission_path / "validation.md"
    val_decision = "UNCERTAIN"
    if validation_path.exists():
        content = validation_path.read_text().lower()
        if "decision: pass" in content:
            val_decision = "PASS"
        elif "decision: fail" in content:
            val_decision = "FAIL"

    audit_path = mission_path / "audit.md"
    audit_decision = "UNCERTAIN"
    if audit_path.exists():
        content = audit_path.read_text().lower()
        if "decision: pass" in content:
            audit_decision = "PASS"
        elif "decision: fail" in content:
            audit_decision = "FAIL"

    scores_path = mission_path / "scores.json"
    scores_data = {}
    if scores_path.exists():
        try:
            scores_data = json.loads(scores_path.read_text())
        except Exception:
            pass

    reasons = []
    if dr_decision == "FAIL":
        reasons.append("Design review failed")
    else:
        reasons.append("Design review passed" if dr_decision == "PASS" else "Design review uncertain")

    if val_decision == "FAIL":
        reasons.append("Validation failed")
    else:
        reasons.append("Validation passed" if val_decision == "PASS" else "Validation uncertain")

    if audit_decision == "FAIL":
        reasons.append("Audit failed")
    else:
        reasons.append("Audit passed" if audit_decision == "PASS" else "Audit uncertain")

    if dr_decision == "FAIL" or val_decision == "FAIL" or audit_decision == "FAIL":
        judgment = "FAIL"
    elif dr_decision == "PASS" and val_decision == "PASS" and audit_decision == "PASS":
        judgment = "PASS"
    else:
        judgment = "UNCERTAIN"

    retry_used = scores_data.get("retry_used", False)

    next_action = "none"
    if judgment == "FAIL":
        next_action = "repair" if not retry_used else "manual_review"
    elif judgment == "UNCERTAIN":
        next_action = "ask_boss" if not retry_used else "manual_review"

    lines = [
        "# Result\n",
        f"Final Judgment: {judgment}\n",
        "\nReasons:\n",
    ]
    for r in reasons:
        lines.append(f"- {r}\n")

    lines.append("\nEvidence Used:\n")
    for doc in ["design_review.md", "validation.md", "audit.md", "scores.json"]:
        lines.append(f"- {doc}\n")

    lines.append(f"\nNext Action: {next_action}\n")

    result_path = mission_path / "result.md"
    result_path.write_text("".join(lines))

    return judgment
