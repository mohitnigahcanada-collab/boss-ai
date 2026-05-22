"""Launch Boss System offices and record their output logs."""
from __future__ import annotations

import logging
import shlex
import subprocess
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable


DIRECTOR_DIR = Path(__file__).resolve().parent
LOG_DIR = DIRECTOR_DIR / "boss-system" / "logs"
MISSION_FILE = DIRECTOR_DIR / "boss-system" / "missions" / "current.md"
BUILD_LOG = LOG_DIR / "codex-build.log"

LOG_DIR.mkdir(parents=True, exist_ok=True)
MISSION_FILE.parent.mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    filename=BUILD_LOG,
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)
logger = logging.getLogger("office_spawner")


OFFICE_LOGS = {
    "codex": LOG_DIR / "office1.log",
    "office1": LOG_DIR / "office1.log",
    "agy": LOG_DIR / "office2.log",
    "office2": LOG_DIR / "office2.log",
    "opencode": LOG_DIR / "office3.log",
    "office3": LOG_DIR / "office3.log",
    "crew": LOG_DIR / "office4.log",
    "office4": LOG_DIR / "office4.log",
}


CODEX_ALLOWED_FLAGS = {
    "--dangerously-bypass-approvals-and-sandbox",
    "--dangerously-bypass-hook-trust",
    "--ignore-user-config",
    "--ignore-rules",
    "--strict-config",
    "--skip-git-repo-check",
    "--ephemeral",
    "--json",
    "--oss",
}

AGY_ALLOWED_FLAGS = {
    "--dangerously-skip-permissions",
    "--print",
    "-p",
    "--sandbox",
    "--continue",
    "-c",
}

OPENCODE_ALLOWED_FLAGS = {
    "--print-logs",
    "--pure",
}


@dataclass
class SpawnResult:
    office: str
    log_file: str
    command: list[str]
    process: subprocess.Popen[str]


def _office_script(office_name: str, task: str, model: str, flags: Iterable[str] | None, log_file: Path) -> str:
    quoted_task = shlex.quote(task)
    quoted_log = shlex.quote(str(log_file))

    raw_flags = list(flags or [])
    valid_flags = []
    if office_name in {"codex", "office1"}:
        valid_flags = [f for f in raw_flags if f in CODEX_ALLOWED_FLAGS]
    elif office_name in {"agy", "office2"}:
        valid_flags = [f for f in raw_flags if f in AGY_ALLOWED_FLAGS]
    elif office_name in {"opencode", "office3"}:
        valid_flags = [f for f in raw_flags if f in OPENCODE_ALLOWED_FLAGS]

    flag_text = " ".join(shlex.quote(str(flag)) for flag in valid_flags)

    if office_name in {"codex", "office1"}:
        autonomous_task = (
            "AUTONOMOUS MODE: Complete the entire task below without stopping or asking "
            "for confirmation. Execute all steps end-to-end. Only stop when done.\n"
            "Do not pause. Do not ask questions. Do not wait for approval.\n\n"
            f"TASK:\n{task}"
        )
        quoted_autonomous_task = shlex.quote(autonomous_task)
        model_flag = f"--model {shlex.quote(model)}" if model and model not in {"none", "gpt-5.5"} else ""
        return (
            "set -o pipefail; "
            f"codex exec --skip-git-repo-check --ephemeral {model_flag} {flag_text} "
            "-c 'sandbox_permissions=[\"disk-full-read-access\",\"network-full-access\"]' "
            f"{quoted_autonomous_task} 2>&1 | tee {quoted_log}"
        )
    if office_name in {"agy", "office2"}:
        wrapped_task = (
            "You are Office 2 in the Boss System. Execute the task below directly.\n"
            "Return only the task result. Do not explain agy, Antigravity, CLI flags, "
            "permissions, print mode, timeout settings, or command-line options.\n"
            "If the task asks for research or analysis, provide the research/analysis itself.\n"
            "If the task is a shell-style command, provide the command output only.\n\n"
            f"TASK:\n{task}"
        )
        quoted_wrapped_task = shlex.quote(wrapped_task)
        return (
            "set -o pipefail; "
            "source ~/.config/boss-system/load-keys.sh 2>/dev/null || true; "
            f"agy --dangerously-skip-permissions {flag_text} --prompt "
            f"{quoted_wrapped_task} 2>&1 | tee {quoted_log}"
        )
    if office_name in {"opencode", "office3"}:
        autonomous_task = (
            "AUTONOMOUS MODE: Complete the entire task below without stopping or asking "
            "for confirmation. Execute all steps end-to-end. Only stop when ALL of the "
            "following are true:\n"
            "1. Every file mentioned in the task exists and has been written\n"
            "2. Every command in the task has been run and produced output\n"
            "3. You have verified your own output matches the task requirements\n"
            "Do not pause. Do not ask questions. Do not wait for approval.\n\n"
            f"TASK:\n{task}\n\n"
            "DONE CONDITION: Write a file called execution.md in the working directory "
            "summarising exactly what you did and confirming completion."
        )
        quoted_autonomous_task = shlex.quote(autonomous_task)
        model_flag = f"--model {shlex.quote(model)}" if model else ""
        return (
            "set -o pipefail; "
            "source ~/.config/boss-system/load-keys.sh 2>/dev/null || true; "
            f"opencode run {model_flag} {flag_text} {quoted_autonomous_task} 2>&1 | tee {quoted_log}"
        )
    if office_name in {"crew", "office4"}:
        crew_python = shlex.quote(str(DIRECTOR_DIR / ".venv-crewai" / "bin" / "python"))
        crew_runner = shlex.quote(str(DIRECTOR_DIR / "crew_runner.py"))
        return (
            "set -o pipefail; "
            "source ~/.config/boss-system/load-keys.sh 2>/dev/null || true; "
            f"{crew_python} {crew_runner} {quoted_task} 2>&1 | tee {quoted_log}"
        )
    raise ValueError(f"Unknown office: {office_name}")


def _write_mission(task: str, office_name: str, model: str) -> None:
    MISSION_FILE.write_text(
        f"# Current Mission\n\nOffice: {office_name}\nModel: {model}\n\n## Task\n{task}\n",
        encoding="utf-8",
    )


def _update_watchdog_state(office_name: str, pid: int, command: list[str], log_file: Path) -> None:
    state_file = DIRECTOR_DIR / "boss-system" / "watchdog_state.json"
    import json
    try:
        if state_file.exists():
            state = json.loads(state_file.read_text(encoding="utf-8"))
        else:
            state = {}
    except Exception:
        state = {}
    try:
        rel_log = str(log_file.relative_to(DIRECTOR_DIR))
    except ValueError:
        rel_log = str(log_file)
    state[office_name] = {
        "pid": pid,
        "log": rel_log,
        "last_cmd": command,
    }
    try:
        state_file.write_text(json.dumps(state, indent=2), encoding="utf-8")
    except Exception as exc:
        logger.warning("Failed to write to watchdog state file: %s", exc)


def spawn_office(
    office_name: str,
    task: str,
    model: str = "",
    flags: Iterable[str] | None = None,
    use_wezterm: bool = False,
) -> SpawnResult:
    """Spawn an office headlessly (or in WezTerm if use_wezterm=True) and return the process plus log path."""
    normalized = office_name.lower()
    log_file = OFFICE_LOGS.get(normalized)
    if not log_file:
        raise ValueError(f"Unknown office: {office_name}")

    log_file.parent.mkdir(parents=True, exist_ok=True)
    _write_mission(task, normalized, model)
    script = _office_script(normalized, task, model, flags, log_file)

    if use_wezterm:
        command = ["wezterm", "start", "--always-new-process", "--", "bash", "-lc", script]
    else:
        command = ["bash", "-lc", script]

    logger.info("spawning office=%s log=%s command=%s", normalized, log_file, command)
    process = subprocess.Popen(command, text=True)
    _update_watchdog_state(normalized, process.pid, command, Path(log_file))
    return SpawnResult(normalized, str(log_file), command, process)


def wait_for_log_result(
    log_file: str | Path,
    timeout: int = 1800,
    stable_seconds: int = 5,
    process: subprocess.Popen | None = None,
) -> str:
    """Wait until an office log exists and stops changing, then return its text.

    If *process* is provided it is killed after log stabilises (fixes opencode hang-after-completion bug).
    """
    path = Path(log_file)
    deadline = time.time() + timeout
    last_size = -1
    last_change = time.time()

    def _kill_process():
        if process is None:
            return
        try:
            if process.poll() is None:
                process.terminate()
                try:
                    process.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    process.kill()
        except Exception:
            pass

    while time.time() < deadline:
        if path.exists():
            size = path.stat().st_size
            if size != last_size:
                last_size = size
                last_change = time.time()
            elif size > 0 and time.time() - last_change >= stable_seconds:
                _kill_process()
                return path.read_text(encoding="utf-8", errors="replace")
        time.sleep(1)

    _kill_process()
    if path.exists():
        return path.read_text(encoding="utf-8", errors="replace")
    raise TimeoutError(f"No log output from {path} within {timeout}s")
