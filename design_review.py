"""Design Review Gate: checks mission spec before building."""
from pathlib import Path


def run_design_review(mission_path: Path) -> dict:
    mission_md = mission_path / "mission.md"
    acceptance_md = mission_path / "acceptance.md"

    checks = {}

    if mission_md.exists():
        content = mission_md.read_text()
        checks["mission_present"] = "pass" if len(content.strip()) > 20 else "fail"
    else:
        checks["mission_present"] = "fail"

    if acceptance_md.exists():
        content = acceptance_md.read_text()
        checks["acceptance_testable"] = "pass" if "- [ ]" in content else "fail"
    else:
        checks["acceptance_testable"] = "fail"

    checks["expected_outputs_explicit"] = "not_applicable"
    checks["risky_actions_identified"] = "not_applicable"

    risky_keywords = ["delete", "rm -rf", "drop", "destroy", "shutdown", "format", "overwrite"]
    if mission_md.exists():
        content = mission_md.read_text().lower()
        has_risky = any(kw in content for kw in risky_keywords)
        if has_risky:
            checks["risky_actions_identified"] = "pass"
            checks["expected_outputs_explicit"] = "uncertain"
        else:
            checks["risky_actions_identified"] = "pass"

    blocking_issues = []
    for check, result in checks.items():
        if result == "fail":
            check_name = check.replace("_", " ").title()
            blocking_issues.append(f"{check_name}: failed")

    decision = "PASS"
    if blocking_issues:
        decision = "FAIL"
    elif any(v == "uncertain" for v in checks.values()):
        decision = "UNCERTAIN"

    lines = [
        "# Design Review\n",
        f"Decision: {decision}\n",
        "\nChecks:\n",
    ]
    for check, result in checks.items():
        lines.append(f"- {check}: {result}\n")

    lines.append("\nBlocking Issues:\n")
    for issue in blocking_issues:
        lines.append(f"- {issue}\n")
    if not blocking_issues:
        lines.append("- none\n")

    design_review_path = mission_path / "design_review.md"
    design_review_path.write_text("".join(lines))

    return {"decision": decision, "checks": checks, "blocking_issues": blocking_issues}
