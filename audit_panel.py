"""Audit Panel
Deterministic audit with structured checks and optional provider review.
Upgraded from trivial "error" word search to 6+ evidence categories.
"""
from pathlib import Path


def run_audit(mission_path: Path, execution_output: str = "", validation: dict | None = None) -> str:
    checks = {}
    blocking_issues = []

    if validation:
        checks["validation_passed"] = "pass" if validation.get("decision") == "PASS" else "fail"
        if checks["validation_passed"] == "fail":
            blocking_issues.append("Validation did not pass")
    else:
        val_path = mission_path / "validation.md"
        if val_path.exists():
            content = val_path.read_text().lower()
            checks["validation_passed"] = "pass" if "decision: pass" in content else "fail"
            if checks["validation_passed"] == "fail":
                blocking_issues.append("Validation did not pass")
        else:
            checks["validation_passed"] = "uncertain"

    exec_md = mission_path / "execution.md"
    if exec_md.exists():
        content = exec_md.read_text().strip()
        checks["execution_non_empty"] = "pass" if len(content) > 50 else "fail"
        if checks["execution_non_empty"] == "fail":
            blocking_issues.append("Execution output is too short or empty")
    else:
        checks["execution_non_empty"] = "fail"
        blocking_issues.append("Execution file missing")

    if execution_output:
        lower = execution_output.lower()
        meta_phrases = [
            "print-timeout", "command-line option", "purpose & details",
            "default value", "example usage", "summary of actions",
            "command not found",
        ]
        found_meta = [p for p in meta_phrases if p in lower]
        if found_meta:
            checks["no_meta_analysis"] = "fail"
            blocking_issues.append(f"Meta-analysis phrases: {', '.join(found_meta)}")
        else:
            checks["no_meta_analysis"] = "pass"
    else:
        checks["no_meta_analysis"] = "uncertain"

    if execution_output:
        lower = execution_output.lower()
        if "traceback" in lower or "error:" in lower:
            checks["no_command_failure"] = "fail"
            blocking_issues.append("Command output contains failure text")
        else:
            checks["no_command_failure"] = "pass"
    else:
        checks["no_command_failure"] = "uncertain"

    acc_path = mission_path / "acceptance.md"
    if acc_path.exists():
        acc_content = acc_path.read_text()
        unchecked = acc_content.count("- [ ]")
        checks["acceptance_addressed"] = "pass" if unchecked == 0 else "uncertain"
    else:
        checks["acceptance_addressed"] = "uncertain"

    checks["tests_evidenced_if_needed"] = "not_applicable"

    provider_reviews = []
    try:
        import secretstorage
        conn = secretstorage.dbus_init()
        coll = secretstorage.get_default_collection(conn)
        provider_reviews.append({
            "provider": "gnome_keyring",
            "status": "available" if coll else "unavailable",
            "useful": False,
            "notes": "Keyring accessible but no provider-specific test was requested",
        })
    except Exception as exc:
        provider_reviews.append({
            "provider": "gnome_keyring",
            "status": "unavailable",
            "useful": False,
            "notes": f"GNOME Keyring not accessible: {exc}",
        })

    if blocking_issues:
        decision = "FAIL"
    elif any(v == "fail" for v in checks.values()):
        decision = "FAIL"
    elif any(v == "uncertain" for v in checks.values()):
        decision = "UNCERTAIN"
    else:
        decision = "PASS"

    lines = [
        "# Audit\n",
        f"Decision: {decision}\n",
        "\nDeterministic Checks:\n",
    ]
    for check, result in checks.items():
        lines.append(f"- {check}: {result}\n")

    lines.append("\nProvider Reviews:\n")
    for pr in provider_reviews:
        lines.append(f"- provider: {pr['provider']}\n")
        lines.append(f"  status: {pr['status']}\n")
        lines.append(f"  useful: {pr['useful']}\n")
        lines.append(f"  notes: {pr['notes']}\n")

    lines.append("\nBlocking Issues:\n")
    for issue in blocking_issues:
        lines.append(f"- {issue}\n")
    if not blocking_issues:
        lines.append("- none\n")

    audit_path = mission_path / "audit.md"
    audit_path.write_text("".join(lines))

    passed_count = sum(1 for v in checks.values() if v == "pass")
    return f"Audit Decision: {decision}\nChecks passed: {passed_count}/{len(checks)}\nBlocking issues: {len(blocking_issues)}"
