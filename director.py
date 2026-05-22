#!/home/mohit/langgraph-env/bin/python
"""Main LangGraph Director for the Boss System.
Upgraded with full gate pipeline: design review → execute → validate → audit → judge → repair(once) → receipt.
"""
from __future__ import annotations

import json
import logging
import subprocess
import urllib.parse
import urllib.request
import uuid
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, TypedDict
from zoneinfo import ZoneInfo

# Define paths early for logging setup
DIRECTOR_DIR = Path(__file__).resolve().parent
LOG_FILE = DIRECTOR_DIR / "boss-system" / "logs" / "codex-build.log"
DIRECTOR_LOG = DIRECTOR_DIR / "boss-system" / "logs" / "director.log"

# Ensure log directories exist before setting up logging
LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
DIRECTOR_LOG.parent.mkdir(parents=True, exist_ok=True)

# Setup logging immediately so 'logger' is available for all subsequent imports
logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)
logger = logging.getLogger("director")

from langgraph.graph import END, StateGraph

# SOTA‑1 checkpoint persistence
try:
    from checkpointer import checkpointer
except ImportError:
    logger.warning("checkpointer module not available. Checkpoint persistence disabled.")
    class _DummyCheckpointer:
        def save(self, session_id, node_name, state):
            pass # Do nothing if checkpointer is not available
    checkpointer = _DummyCheckpointer()

from model_router import classify_task
from office_spawner import spawn_office, wait_for_log_result
from vision_node import vision_node

try:
    from builderbrain_client import get_context, propose_task, save_lesson
    _BUILDERBRAIN_CLIENT_AVAILABLE = True
except ImportError:
    _BUILDERBRAIN_CLIENT_AVAILABLE = False
    # Define dummy functions if the module is not available
    def get_context(task: str) -> dict[str, Any]:
        logger.warning("builderbrain_client not available. Using dummy get_context.")
        return {"available": False, "reason": "builderbrain_client not imported"}

    def propose_task(task: str) -> dict[str, Any]:
        logger.warning("builderbrain_client not available. Using dummy propose_task.")
        return {"risk": "Medium", "approved": True, "notes": "Dummy proposal due to missing builderbrain_client"}

    def save_lesson(user_task: str, result: str, worked: str, failed: str) -> dict[str, Any]:
        logger.warning("builderbrain_client not available. Using dummy save_lesson.")
        return {"status": "Lesson not saved", "reason": "builderbrain_client not imported"}


try:
    from notifier import notify_done, notify_stuck
    _NOTIFIER_AVAILABLE = True
except ImportError:
    _NOTIFIER_AVAILABLE = False
    logger.warning("notifier module not available. Notifications disabled.")


def _checkpoint_save(session_id, node_name, state):
    try:
        checkpointer.save(session_id, node_name, state)
    except Exception:
        pass  # telemetry failure must never kill the mission


class DirectorState(TypedDict, total=False):
    session_id: str
    user_task: str
    client: str
    preferred_office: str
    context: dict[str, Any]
    office: str
    model: str
    flags: list[str]
    timeout: int
    mode: str
    route_reason: str
    risk: str
    approved: bool
    approval_notes: str
    result: str
    lesson: dict[str, Any]
    force_approve: bool
    # Extended gate state
    mission_id: str
    mission_path_str: str
    execution_output: str
    validation_result_str: str
    audit_result_str: str
    judgment: str
    repair_attempted: bool
    repair_count: int
    chance_of_success: int
    sandbox: bool
    thread_id: str
    run_id: str


def _append_director_log(message: str) -> None:
    # Directory creation is now handled at startup, but keep this as a safeguard
    DIRECTOR_LOG.parent.mkdir(parents=True, exist_ok=True)
    with DIRECTOR_LOG.open("a", encoding="utf-8") as handle:
        handle.write(message.rstrip() + "\n")


def context_node(state: DirectorState) -> DirectorState:
    task = state["user_task"]
    # Ensure a session_id exists – for safety on first node
    if not state.get("session_id"):
        state["session_id"] = str(uuid.uuid4())
    context = get_context(task)
    logger.info("context fetched available=%s", context.get("available", True))
    output = {"context": context, "session_id": state["session_id"]}
    new_state = {**state, **output}
    _checkpoint_save(state.get("session_id"), "context_node", new_state)
    return output


def classify_node(state: DirectorState) -> DirectorState:
    route = classify_task(state["user_task"])
    preferred_office = state.get("preferred_office", "").strip().lower()
    if preferred_office:
        from model_router import OFFICE_DEFAULT_MODEL, OFFICES, _valid_model
        if preferred_office in OFFICES:
            route["office"] = preferred_office
            route["model"] = _valid_model(preferred_office, OFFICE_DEFAULT_MODEL.get(preferred_office, ""))
            route["reason"] = f"MCP preferred_office override: {preferred_office}"
    output = {
        "office": route["office"],
        "model": route["model"],
        "flags": route["flags"],
        "timeout": route["timeout"],
        "mode": route["mode"],
        "route_reason": route["reason"],
    }
    new_state = {**state, **output}
    _checkpoint_save(state.get("session_id"), "classify_node", new_state)
    return output


def risk_node(state: DirectorState) -> DirectorState:
    # Force‑approve bypasses the normal risk flow
    if state.get("force_approve"):
        proposal = propose_task(state["user_task"])
        risk = str(proposal.get("risk", "Medium"))
        output = {"risk": f"{risk} (approved by Boss)", "approved": True, "approval_notes": "Boss override"}
        new_state = {**state, **output}
        _checkpoint_save(state.get("session_id"), "risk_node", new_state)
        return output

    proposal = propose_task(state["user_task"])
    risk = str(proposal.get("risk", "Medium"))
    approved = bool(proposal.get("approved", risk.lower() not in {"high", "critical"}))
    notes = str(proposal.get("notes", ""))

    if risk.lower() in {"high", "critical"} and not approved:
        result = f"Needs user approval before execution. Risk={risk}. {notes}"
        logger.warning(result)
        output = {"risk": risk, "approved": False, "approval_notes": notes, "result": result}
        new_state = {**state, **output}
        _checkpoint_save(state.get("session_id"), "risk_node", new_state)
        return output
    output = {"risk": risk, "approved": True, "approval_notes": notes}
    new_state = {**state, **output}
    _checkpoint_save(state.get("session_id"), "risk_node", new_state)
    return output


_FALLBACK_ORDER = ["opencode", "director"]
_SAFE_SHELL_CMDS = {
    "echo", "pwd", "ls", "date", "whoami", "cat", "head", "tail", "wc", "df", "uptime",
}


def _is_safe_shell_task(task: str) -> bool:
    parts = task.strip().split()
    return bool(parts and parts[0] in _SAFE_SHELL_CMDS)


def _answer_direct_info_task(task: str) -> str | None:
    text = task.lower()
    if "toronto" not in text or not any(word in text for word in ("weather", "time", "date")):
        return None

    tz = ZoneInfo("America/Toronto")
    now = datetime.now(tz)
    tomorrow = now + timedelta(days=1)
    lines = [
        f"Toronto now: {now.strftime('%A, %B %-d, %Y, %-I:%M %p %Z')}",
        f"Toronto tomorrow: {tomorrow.strftime('%A, %B %-d, %Y, %-I:%M %p %Z')}",
    ]

    if "weather" in text:
        city = urllib.parse.quote("Toronto")
        url = f"https://wttr.in/{city}?format=j1"
        try:
            with urllib.request.urlopen(url, timeout=8) as response:
                data = json.loads(response.read().decode("utf-8"))
            current = data["current_condition"][0]
            desc = current["weatherDesc"][0]["value"]
            lines.insert(
                0,
                "Toronto weather now: "
                f"{desc}, {current['temp_C']} C/{current['temp_F']} F "
                f"(feels like {current['FeelsLikeC']} C/{current['FeelsLikeF']} F), "
                f"humidity {current['humidity']}%, wind {current['windspeedKmph']} km/h.",
            )
        except Exception as exc:
            lines.insert(0, f"Toronto weather now: unavailable ({exc}).")

    return "\n".join(lines)


def _review_result(original_task: str, result: str) -> dict:
    """Ask a fast LLM if the result actually completes the original task.
    Returns {"complete": bool, "feedback": str}.
    """
    try:
        from model_pool import generate
        prompt = (
            f"ORIGINAL TASK:\n{original_task[:1000]}\n\n"
            f"AGENT RESULT (first 2000 chars):\n{result[:2000]}\n\n"
            "Does the result FULLY complete the original task? "
            "Answer ONLY with a JSON object like: "
            '{\"complete\": true, \"feedback\": \"\"} or '
            '{\"complete\": false, \"feedback\": \"What is missing and what must be done\"}. '
            "No other text."
        )
        raw = generate(prompt, system="You are a strict code reviewer. Reply ONLY with valid JSON.")
        import re
        m = re.search(r'\{.*\}', raw, re.DOTALL)
        if m:
            parsed = json.loads(m.group())
            return {
                "complete": bool(parsed.get("complete", True)),
                "feedback": str(parsed.get("feedback", "")),
            }
    except Exception:
        pass
    return {"complete": True, "feedback": ""}


def _execute_office(
    office: str,
    task: str,
    model: str,
    flags: list[str],
    timeout: int,
    mission_path_str: str = "",
) -> str:
    if office == "director":
        if not _is_safe_shell_task(task):
            direct_info = _answer_direct_info_task(task)
            if direct_info:
                return direct_info

            from model_pool import generate

            system = (
                "You are the Director's fast answer path. Answer the user's "
                "request directly and concisely. Do not run shell commands."
            )
            return generate(task, system=system)

        completed = subprocess.run(
            task,
            shell=True,
            cwd=DIRECTOR_DIR,
            text=True,
            capture_output=True,
            timeout=timeout,
        )
        result = completed.stdout + completed.stderr
        if completed.returncode:
            result = f"Director command failed with exit {completed.returncode}\n{result}"
        return result

    spawn = spawn_office(
        office,
        task,
        model=model,
        flags=flags,
        mission_path=mission_path_str or None,
    )
    return wait_for_log_result(spawn.log_file, timeout=timeout, process=spawn.process)


def _is_bad_result(result: str) -> bool:
    if not result or not result.strip():
        return True
    lower = result.lower()
    if any(phrase in lower for phrase in (
        "print-timeout", "command-line option", "purpose & details",
        "default value", "example usage", "summary of actions",
        "command not found", "director command failed",
    )):
        return True
    return False


def _write_mission_status(mission_path_str: str, result: str, task: str, office: str) -> None:
    if not mission_path_str:
        return
    mission_path = Path(mission_path_str)
    status_path = mission_path / "status.json"
    if status_path.exists():
        return
    lower = (result or "").lower()
    task_completed = not any(marker in lower for marker in ("traceback", "error:", "exception", "failed"))
    payload = {
        "task_completed": task_completed,
        "commands_run": [f"office:{office}"],
        "files_touched": ["execution.md"],
        "evidence": [result[-500:] if result else "No output captured"],
        "errors": [] if task_completed else [result[-500:] if result else "Execution failed"],
        "task": task,
    }
    status_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")


# ---------- New Gate Nodes ----------

_HIGH_RISK_KEYWORDS = ["delete", "rm -rf", "drop", "destroy", "shutdown", "format", "overwrite", "remove"]


def _is_high_risk_task(task: str) -> bool:
    text = task.lower()
    return any(kw in text for kw in _HIGH_RISK_KEYWORDS)


def design_review_node(state: DirectorState) -> DirectorState:
    """Create mission, run design review, set up mission state for serious tasks."""
    task = state["user_task"]
    if _is_safe_shell_task(task):
        output = {}
        new_state = {**state, **output}
        _checkpoint_save(state.get("session_id"), "design_review_node", new_state)
        return output

    from mission_compiler import create_mission
    from research_panel import collect_research
    from design_review import run_design_review
    from mission_board import create_board_item, update_board_state

    # Block high-risk tasks that require Boss approval
    if _is_high_risk_task(task) and not state.get("force_approve"):
        result = f"High-risk task blocked: '{task}' requires Boss approval before execution."
        logger.warning(result)
        mission = create_mission(task)
        mission_id = mission["mission_id"]
        mission_path = mission["path"]
        collect_research(task, mission_path)
        dr_result = run_design_review(mission_path)
        create_board_item(mission_id, task)
        update_board_state(mission_id, "blocked", current_gate="design_review",
                           blocking_reason="High-risk task requires Boss approval")
        output = {"mission_id": mission_id, "mission_path_str": str(mission_path),
                  "result": result, "approved": False}
        new_state = {**state, **output}
        _checkpoint_save(state.get("session_id"), "design_review_node", new_state)
        return output

    mission = create_mission(task)
    mission_id = mission["mission_id"]
    mission_path = mission["path"]
    mission_path_str = str(mission_path)

    collect_research(task, mission_path)
    dr_result = run_design_review(mission_path)

    create_board_item(mission_id, task)
    update_board_state(mission_id, "design_review_passed" if dr_result["decision"] == "PASS" else "blocked",
                       current_gate="design_review")

    if dr_result["decision"] == "FAIL" and dr_result["blocking_issues"]:
        result = f"Design review blocked: {'; '.join(dr_result['blocking_issues'])}"
        logger.warning(result)
        output = {"mission_id": mission_id, "mission_path_str": mission_path_str,
                "result": result, "approved": False}
        new_state = {**state, **output}
        _checkpoint_save(state.get("session_id"), "design_review_node", new_state)
        return output

    output = {"mission_id": mission_id, "mission_path_str": mission_path_str}
    new_state = {**state, **output}
    _checkpoint_save(state.get("session_id"), "design_review_node", new_state)
    return output


def execute_node(state: DirectorState) -> DirectorState:
    if not state.get("approved", False):
        output = {"result": state.get("result", "Execution skipped pending approval.")}
        new_state = {**state, **output}
        _checkpoint_save(state.get("session_id"), "execute_node", new_state)
        return output

    task = state["user_task"]
    if _is_high_risk_task(task) and not state.get("force_approve"):
        msg = f"BLOCKED: high-risk task '{task}' refused at execution gate."
        logger.warning(msg)
        output = {"result": msg, "approved": False}
        new_state = {**state, **output}
        _checkpoint_save(state.get("session_id"), "execute_node", new_state)
        return output

    office = state.get("office", "director")
    model = state.get("model", "")
    flags = state.get("flags", [])
    timeout = int(state.get("timeout", 1800))
    client = state.get("client", "")
    mission_path_str = state.get("mission_path_str", "")
    client_note = f" client={client}" if client else ""
    _append_director_log(f"TASK STARTED office={office}{client_note} task={task}")

    # For serious tasks, use handoff prompt
    if mission_path_str:
        mission_path = Path(mission_path_str)
        from mission_compiler import build_handoff_prompt
        handoff = build_handoff_prompt(mission_path)
        office = "opencode"
        task = handoff

    attempt_chain = [office]
    for fb in _FALLBACK_ORDER:
        if fb not in attempt_chain:
            attempt_chain.append(fb)

    last_error = ""
    for attempt_office in attempt_chain:
        try:
            from model_router import _valid_model
            attempt_model = _valid_model(attempt_office, model)
            current_task = task
            result = _execute_office(
                attempt_office,
                current_task,
                attempt_model,
                flags,
                timeout,
                mission_path_str=mission_path_str,
            )
            if _is_bad_result(result) and attempt_office == office:
                raise RuntimeError(f"Office {office} produced unusable output, trying fallback")
            if attempt_office != office:
                _append_director_log(f"FALLBACK used office={attempt_office} (primary={office} failed)")
            _append_director_log(f"TASK RESULT office={attempt_office}\n{result[-4000:]}")

            # Review-retry loop: re-run if reviewer says task is incomplete (max 2 retries)
            original_task = state["user_task"]
            for retry_num in range(1, 3):
                review = _review_result(original_task, result)
                if review["complete"]:
                    break
                feedback = review["feedback"]
                _append_director_log(
                    f"REVIEW retry={retry_num} office={attempt_office} incomplete: {feedback}"
                )
                current_task = (
                    f"{original_task}\n\n"
                    + (
                        f"MISSION OUTPUT FOLDER: {mission_path_str}\n"
                        if mission_path_str else ""
                    )
                    +
                    f"PREVIOUS ATTEMPT WAS INCOMPLETE. REVIEWER FEEDBACK:\n{feedback}\n\n"
                    "Fix all issues listed above and complete the task fully."
                )
                result = _execute_office(
                    attempt_office,
                    current_task,
                    attempt_model,
                    flags,
                    timeout,
                    mission_path_str=mission_path_str,
                )
                _append_director_log(f"RETRY {retry_num} RESULT office={attempt_office}\n{result[-2000:]}")

            if mission_path_str:
                exec_path = Path(mission_path_str) / "execution.md"
                exec_path.write_text(result)
                _write_mission_status(mission_path_str, result, state.get("user_task", ""), attempt_office)
                return {"execution_output": result, "office": attempt_office}
            return {"result": result, "office": attempt_office}
        except Exception as exc:
            last_error = str(exc)
            logger.warning("Office %s failed: %s", attempt_office, exc)

    return {"result": f"All offices failed. Last error: {last_error}"}


def validate_node(state: DirectorState) -> DirectorState:
    mission_path_str = state.get("mission_path_str", "")
    if not mission_path_str:
        return {}

    from validation_gate import run_validation
    mission_path = Path(mission_path_str)
    val_result = run_validation(mission_path,
                                task=state.get("user_task", ""),
                                result=state.get("execution_output", ""),
                                office=state.get("office", ""))
    return {"validation_result_str": json.dumps(val_result)}


def audit_node(state: DirectorState) -> DirectorState:
    mission_path_str = state.get("mission_path_str", "")
    if not mission_path_str:
        return {}

    from audit_panel import run_audit
    mission_path = Path(mission_path_str)
    val_result_str = state.get("validation_result_str", "{}")
    try:
        validation_result = json.loads(val_result_str)
    except Exception:
        validation_result = None
    audit_summary = run_audit(mission_path,
                              execution_output=state.get("execution_output", ""),
                              validation=validation_result)
    return {"audit_result_str": audit_summary}


def judge_node(state: DirectorState) -> DirectorState:
    mission_path_str = state.get("mission_path_str", "")
    if not mission_path_str:
        return {}

    from result_judge import judge as run_judge
    from provider_scores import write_scores
    from mission_board import update_board_state

    mission_path = Path(mission_path_str)

    judgment = run_judge(mission_path)

    # Read decisions from disk (fresh after each gate pass)
    result_text = (mission_path / "result.md").read_text() if (mission_path / "result.md").exists() else ""
    audit_text = (mission_path / "audit.md").read_text() if (mission_path / "audit.md").exists() else ""
    val_text = (mission_path / "validation.md").read_text() if (mission_path / "validation.md").exists() else ""

    final_judgment = "pass" if "Final Judgment: PASS" in result_text else ("fail" if "Final Judgment: FAIL" in result_text else "uncertain")
    audit_decision = "pass" if "Decision: PASS" in audit_text else "fail"
    val_decision = "pass" if "Decision: PASS" in val_text else "fail"

    # Read design review decision from disk
    dr_text = (mission_path / "design_review.md").read_text() if (mission_path / "design_review.md").exists() else ""
    dr_decision = "pass" if "Decision: PASS" in dr_text else ("fail" if "Decision: FAIL" in dr_text else "uncertain")

    try:
        update_board_state(mission_path.name,
                           "done" if judgment == "PASS" else "audit_failed",
                           current_gate="judge")
    except Exception:
        pass

    repair_used = state.get("repair_count", 0) > 0

    write_scores(mission_path, {
        "design_review": dr_decision,
        "validation": val_decision,
        "audit": audit_decision,
        "final_judgment": final_judgment,
        "retry_used": repair_used,
        "issues_found": 0 if judgment == "PASS" else 1,
    })

    return {"judgment": judgment}


def repair_node(state: DirectorState) -> DirectorState:
    mission_path_str = state.get("mission_path_str", "")
    if not mission_path_str:
        return {}

    from self_healer import heal_and_run
    from mission_board import update_board_state

    mission_path = Path(mission_path_str)
    repair_count = state.get("repair_count", 0) + 1

    try:
        update_board_state(mission_path.name, "repairing", current_gate="repair")
    except Exception:
        pass

    existing_output = state.get("execution_output", "")
    py_artifacts = list(mission_path.glob("*.py"))
    if not py_artifacts:
        repair_output = "Repair skipped: no Python artifacts in mission output."
        combined = existing_output if existing_output.strip() else repair_output
        if not existing_output.strip():
            (mission_path / "execution.md").write_text(combined)
        return {"execution_output": combined, "repair_count": repair_count, "repair_attempted": True}

    test_cmd = "python -m py_compile " + " ".join(str(path) for path in py_artifacts)
    result = heal_and_run(test_cmd, max_retries=3)
    repair_output = result.get("output", "")
    combined_output = existing_output
    if repair_output.strip():
        combined_output = (
            (existing_output.rstrip() + "\n\n" if existing_output.strip() else "")
            + "## Repair Output\n"
            + repair_output
        )
    if combined_output.strip():
        (mission_path / "execution.md").write_text(combined_output)

    return {"execution_output": combined_output, "repair_count": repair_count, "repair_attempted": True}


def receipt_node(state: DirectorState) -> DirectorState:
    mission_path_str = state.get("mission_path_str", "")
    if not mission_path_str:
        return {}

    from receipt_writer import write_receipt
    from mission_board import update_board_state

    mission_path = Path(mission_path_str)
    judgment = state.get("judgment", "UNCERTAIN")

    write_receipt(mission_path, state)

    board_state = "done" if judgment == "PASS" else "blocked"
    try:
        update_board_state(
            mission_path.name,
            board_state,
            current_gate="receipt",
            blocking_reason="" if judgment == "PASS" else f"Final judgment was {judgment}",
        )
    except Exception:
        pass

    audit_result_str = state.get("audit_result_str", "")
    result = f"Mission {mission_path.name} completed. Judgment: {judgment}\n{audit_result_str}"

    return {"result": result}


def report_node(state: DirectorState) -> DirectorState:
    result = state.get("result", "")
    summary = result[-4000:] if len(result) > 4000 else result
    _append_director_log(f"TASK REPORT\n{summary}")
    if _NOTIFIER_AVAILABLE:
        goal = state.get("user_task", "")
        office = state.get("office", "unknown")
        mission_id = state.get("session_id", "unknown")
        judgment = state.get("judgment", "PASS")
        if judgment == "PASS" or not state.get("mission_path_str"):
            try:
                notify_done(goal, summary, office, mission_id)
            except Exception:
                pass
        else:
            try:
                notify_stuck(goal, f"Judgment={judgment}. {summary[:200]}", mission_id)
            except Exception:
                pass
    return {"result": summary}


def learn_node(state: DirectorState) -> DirectorState:
    result = state.get("result", "")
    worked = "Director graph completed through report_node."
    failed = "" if state.get("approved", False) else "Execution paused for approval."
    lesson = save_lesson(state["user_task"], result, worked, failed)
    try:
        import lesson_store
        success = bool(result) and not result.lower().startswith("error")
        lesson_store.save(
            task=state["user_task"],
            office=state.get("office", "unknown"),
            model=state.get("model", ""),
            success=success,
            elapsed_secs=0.0,
            result_preview=result,
        )
    except Exception:
        pass
    return {"lesson": lesson}


# ---------- Routing Helpers ----------

def _after_design_review(state: DirectorState) -> str:
    if "result" in state and "blocked" in state.get("result", "").lower():
        return "report"
    return "execute"


def _after_execute(state: DirectorState) -> str:
    if state.get("mission_path_str"):
        return "validate"
    return "report"


def _after_judge(state: DirectorState) -> str:
    judgment = state.get("judgment", "PASS")
    repair_count = state.get("repair_count", 0)
    if judgment in ("FAIL", "UNCERTAIN") and repair_count < 1:
        return "repair"
    return "receipt"


# ---------- Graph Wiring ----------

graph = StateGraph(DirectorState)
from telemetry import trace_node
graph.add_node("context", trace_node(context_node))
graph.add_node("classify", trace_node(classify_node))
graph.add_node("risk", trace_node(risk_node))
graph.add_node("design_review", trace_node(design_review_node))
graph.add_node("vision", trace_node(vision_node))
graph.add_node("execute", trace_node(execute_node))
graph.add_node("validate", trace_node(validate_node))
graph.add_node("audit", trace_node(audit_node))
graph.add_node("judge", trace_node(judge_node))
graph.add_node("repair", trace_node(repair_node))
graph.add_node("receipt", trace_node(receipt_node))
graph.add_node("report", trace_node(report_node))
graph.add_node("learn", trace_node(learn_node))

graph.add_edge("context", "classify")
graph.add_edge("classify", "risk")
graph.add_edge("risk", "design_review")
graph.add_conditional_edges(
    "design_review", _after_design_review, {"execute": "vision", "report": "report"}
)


def _after_vision(state):
    if state.get("force_approve"):
        return "execute"
    if state.get("chance_of_success", 100) < 80:
        return "report"
    return "execute"


graph.add_conditional_edges("vision", _after_vision, {"execute": "execute", "report": "report"})
graph.add_conditional_edges("execute", _after_execute, {"validate": "validate", "report": "report"})
graph.add_edge("validate", "audit")
graph.add_edge("audit", "judge")
graph.add_conditional_edges("judge", _after_judge, {"receipt": "receipt", "repair": "repair"})
graph.add_edge("repair", "validate")
graph.add_edge("receipt", "report")
graph.add_edge("report", "learn")
graph.add_edge("learn", END)
graph.set_entry_point("context")

app = graph.compile()


# import threading  # removed lock per task
# _run_lock removed per task

def run(
    user_task: str,
    force_approve: bool = False,
    client: str = "",
    preferred_office: str = "",
    sandbox: bool = False,
    thread_id: str | None = None,
    run_id: str | None = None,
) -> DirectorState:
    initial: DirectorState = {"user_task": user_task, "session_id": str(uuid.uuid4())}
    if force_approve:
        initial["force_approve"] = True
    if client:
        initial["client"] = client
    if preferred_office:
        initial["preferred_office"] = preferred_office
    if sandbox:
        initial["sandbox"] = True
    if thread_id:
        initial["thread_id"] = thread_id
    if run_id:
        initial["run_id"] = run_id
    return app.invoke(initial)


if __name__ == "__main__":
    task = input("Boss task: ").strip()
    if not task:
        raise SystemExit("No task provided.")
    final_state = run(task)
    print(final_state.get("result", ""))
