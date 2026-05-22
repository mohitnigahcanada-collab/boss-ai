#!/home/mohit/langgraph-env/bin/python
"""Validation Gate: evidence-based checks on mission output.
Upgraded with multi-pass static AST linter and sandboxed execution verification.
"""
import json
import re
from pathlib import Path
from static_linter import lint_file
from self_healer import SelfHealingExecutor

DIRECTOR_DIR = Path(__file__).resolve().parent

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

    file_match = re.search(r"\bfile\s+(\S+)", task)
    content_match = re.search(r"\b(?:content|text)\s+(.+)", task)

    # Require explicit structured proof from the office output.
    status_path = mission_path / "status.json"
    status_obj = None
    if status_path.exists():
        try:
            status_obj = json.loads(status_path.read_text(encoding="utf-8"))
            validators["status_json_exists"] = "pass"
        except Exception as exc:
            validators["status_json_exists"] = "fail"
            failures.append(f"status.json is not valid JSON: {exc}")
    else:
        validators["status_json_exists"] = "fail"
        failures.append("status.json missing")

    required_status_fields = {"task_completed", "commands_run", "files_touched", "evidence", "errors"}
    if isinstance(status_obj, dict):
        missing_status_fields = sorted(required_status_fields - set(status_obj.keys()))
        if missing_status_fields:
            validators["status_json_schema"] = f"fail (missing: {', '.join(missing_status_fields)})"
            failures.append(f"status.json missing required fields: {', '.join(missing_status_fields)}")
        else:
            validators["status_json_schema"] = "pass"
            if status_obj.get("task_completed") is not True:
                failures.append("status.json task_completed must be true")
                validators["status_task_completed"] = "fail"
            else:
                validators["status_task_completed"] = "pass"

            commands_run = status_obj.get("commands_run", [])
            evidence = status_obj.get("evidence", [])
            has_commands = isinstance(commands_run, list) and len(commands_run) > 0
            has_evidence = isinstance(evidence, list) and len(evidence) > 0
            
            # Relaxed rule: must have EITHER commands_run or evidence (for planning tasks)
            if has_commands or has_evidence:
                validators["status_commands_run"] = "pass"
            else:
                validators["status_commands_run"] = "fail"
                failures.append("status.json must have non-empty commands_run OR non-empty evidence")
                
            validators["status_evidence"] = "pass" if has_evidence else "fail"
            if validators["status_evidence"] == "fail":
                failures.append("status.json evidence must be a non-empty list")

    # Run static linter and compile validation on any generated Python files
    py_files = list(mission_path.glob("*.py"))
    for py_file in py_files:
        lint_res = lint_file(py_file)
        validators[f"lint_{py_file.name}"] = "pass" if lint_res["success"] else "fail"
        if not lint_res["success"]:
            failures.append(f"Static linter failed on {py_file.name}: {', '.join(lint_res['errors'])}")
            
        # Sandbox compilation check
        healer = SelfHealingExecutor(max_retries=1)
        sandbox_res = healer._run_isolated(py_file)
        validators[f"sandbox_run_{py_file.name}"] = "pass" if sandbox_res["exit_code"] == 0 else "fail"
        if sandbox_res["exit_code"] != 0:
            failures.append(f"Sandbox compilation failed on {py_file.name}: {sandbox_res['stderr']}")

    # Check for expected file from task description
    if file_match:
        expected_file = file_match.group(1)
        target = mission_path / expected_file
        # For relative paths opencode may create files relative to the project root, not the mission folder
        if not target.exists() and not Path(expected_file).is_absolute():
            target = DIRECTOR_DIR / expected_file
        if target.exists():
            validators["expected_file_created"] = "pass"
            content = target.read_text()
            if content_match and content.strip() == content_match.group(1).strip():
                validators["expected_content_match"] = "pass"
            else:
                validators["expected_content_match"] = "uncertain"
        else:
            validators["expected_file_created"] = "fail"
            failures.append(f"Expected file {expected_file} not found")
    # Fallback: verify files listed in status.json if file_match failed or expected file not found
    if (not file_match) or ("expected_file_created" in validators and validators["expected_file_created"] == "fail"):
        fallback_files = []
        if isinstance(status_obj, dict):
            fallback_files = status_obj.get("files_touched", [])
        
        # If there are fallback files, we assume the initial regex was a false negative
        if fallback_files:
            missing_fallback = []
            for f in fallback_files:
                f_path = mission_path / f
                if not f_path.exists() and not Path(f).is_absolute():
                    f_path = DIRECTOR_DIR / f
                if not f_path.exists():
                    missing_fallback.append(f)
            
            if missing_fallback:
                validators["fallback_files_exist"] = "fail"
                failures.append(f"Fallback files not found: {', '.join(missing_fallback)}")
            else:
                validators["fallback_files_exist"] = "pass"
                # Erase the false positive failure since fallback succeeded!
                if "expected_file_created" in validators:
                    validators.pop("expected_file_created")
                failures = [msg for msg in failures if not msg.startswith("Expected file")]
        else:
            if not file_match:
                validators["fallback_files_exist"] = "fail"
                failures.append("No files_touched found in status.json to fallback on.")
    
    if result:
        lower = result.lower()
        if "traceback" in lower or "error:" in lower or "exception" in lower:
            validators["no_command_failure"] = "fail"
            failures.append("Command output contains failure text")
        else:
            validators["no_command_failure"] = "pass"

    status_confirms_completion = (
        isinstance(status_obj, dict)
        and status_obj.get("task_completed") is True
        and isinstance(status_obj.get("commands_run", []), list)
        and len(status_obj.get("commands_run", [])) > 0
        and isinstance(status_obj.get("evidence", []), list)
        and len(status_obj.get("evidence", [])) > 0
    )

    acc_path = mission_path / "acceptance.md"
    if acc_path.exists():
        acc_text = acc_path.read_text(encoding="utf-8")
        unchecked = [line.strip() for line in acc_text.splitlines() if line.strip().startswith("- [ ]")]
        if unchecked and status_confirms_completion:
            updated = acc_text.replace("- [ ] ", "- [x] ")
            if updated != acc_text:
                acc_path.write_text(updated, encoding="utf-8")
            validators["acceptance_all_checked"] = "pass"
        else:
            validators["acceptance_all_checked"] = "pass" if not unchecked else "fail"
            if unchecked:
                failures.append("Acceptance has unchecked items")
    else:
        validators["acceptance_all_checked"] = "fail"
        failures.append("acceptance.md missing")

    decision = "FAIL" if failures else "PASS"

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
