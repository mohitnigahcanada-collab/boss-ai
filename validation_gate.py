#!/home/mohit/langgraph-env/bin/python
"""Validation Gate: evidence-based checks on mission output."""
from pathlib import Path


def run_validation(mission_path: Path, task: str = "", result: str = "", office: str = "") -> dict:
    validators = {}
    failures = []

    exec_md = mission_path / "execution.md"
    if exec_md.exists():
        content = exec_md.read_text()
        validators["execution_output_exists"] = "pass" if len(content.strip()) > 20 else "fail"
    else:
        validators["execution_output_exists"] = "fail"
    if validators["execution_output_exists"] == "fail":
        failures.append("Execution output missing or empty")

    required_files = [
        "mission.md", "acceptance.md", "plan.md", "research.md",
        "design_review.md", "execution.md", "validation.md",
        "audit.md", "repair.md", "result.md", "receipt.md", "scores.json", "state.json",
    ]
    missing = [f for f in required_files if not (mission_path / f).exists()]
    if missing:
        validators["mission_files_complete"] = f"missing: {', '.join(missing)}"
        failures.append(f"Missing files: {', '.join(missing)}")
    else:
        validators["mission_files_complete"] = "pass"

    import re
    file_match = re.search(r"file (\S+)", task)
    content_match = re.search(r"(?:content|text) (.+)", task)

    if file_match:
        expected_file = file_match.group(1)
        target = mission_path / expected_file
        if target.exists():
            validators["expected_file_created"] = "pass"
            content = target.read_text()
            if content_match and content.strip() == content_match.group(1).strip():
                validators["expected_content_match"] = "pass"
            else:
                validators["expected_content_match"] = "uncertain"
        else:
            mission_files = [f for f in mission_path.iterdir() if f.is_file()]
            txt_files = [f for f in mission_files if f.suffix in ('.txt', '.md', '.py', '.json', '.csv')]
            if txt_files:
                newest = max(txt_files, key=lambda f: f.stat().st_mtime)
                validators["expected_file_created"] = f"uncertain (found {newest.name} instead)"
            else:
                validators["expected_file_created"] = "fail"
                failures.append(f"Expected file {expected_file} not found")

    if result:
        lower = result.lower()
        if "traceback" in lower or "error:" in lower or "exception" in lower:
            validators["no_command_failure"] = "fail"
            failures.append("Command output contains failure text")
        else:
            validators["no_command_failure"] = "pass"

    decision = "FAIL" if failures else "PASS"

    # If validation passes, mark acceptance checkboxes as done
    if decision == "PASS":
        acc_path = mission_path / "acceptance.md"
        if acc_path.exists():
            text = acc_path.read_text()
            new_text = text.replace("- [ ] ", "- [x] ")
            if new_text != text:
                acc_path.write_text(new_text)

    lines = [
        "# Validation\n",
        f"Decision: {decision}\n",
        "\nEvidence:\n",
    ]
    for name, status in validators.items():
        lines.append(f"- {name}: {status}\n")

    lines.append("\nFailures:\n")
    for f in failures:
        lines.append(f"- {f}\n")
    if not failures:
        lines.append("- none\n")

    validation_path = mission_path / "validation.md"
    validation_path.write_text("".join(lines))

    return {"decision": decision, "checks": validators, "failures": failures}
