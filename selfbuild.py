"""Self-build loop: reads TASKS.md, generates each file via model_pool fallback chain."""
from __future__ import annotations

import argparse
import ast
import datetime
import re
import subprocess
import sys
from pathlib import Path

DIRECTOR_DIR = Path(__file__).resolve().parent
TASKS_FILE = DIRECTOR_DIR / "TASKS.md"
LOG_FILE = DIRECTOR_DIR / "boss-system" / "logs" / "selfbuild.log"


def _log(message: str) -> None:
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
    ts = datetime.datetime.now().isoformat(timespec="seconds")
    with LOG_FILE.open("a", encoding="utf-8") as f:
        f.write(f"[{ts}] {message}\n")


def _pending_tasks(lines: list[str]) -> list[tuple[int, str]]:
    return [(i, line[5:].strip()) for i, line in enumerate(lines) if line.startswith("- [ ]")]


def _extract_code(raw: str) -> str:
    """Pull Python code from model output — handles fenced blocks and leading prose."""
    # Prefer content inside first ``` block
    fenced = re.search(r"```[a-zA-Z]*\n(.*?)```", raw, re.DOTALL)
    if fenced:
        return fenced.group(1).strip()
    # Fall back: find first line that looks like Python code
    lines = raw.splitlines()
    for i, line in enumerate(lines):
        stripped = line.strip()
        if stripped.startswith(("import ", "from ", "def ", "class ", "#!", '"""', "'''")):
            return "\n".join(lines[i:]).strip()
    return raw.strip()


def _parse_target_path(task: str) -> Path | None:
    """Extract the file path from 'Create ~/.../<file>.py: ...' tasks."""
    m = re.match(r"Create\s+([\S]+\.py)", task, re.IGNORECASE)
    if not m:
        return None
    raw = m.group(1)
    return Path(raw).expanduser()


def _syntax_ok(path: Path) -> tuple[bool, str]:
    try:
        ast.parse(path.read_text(encoding="utf-8"))
        return True, "syntax OK"
    except SyntaxError as exc:
        return False, f"SyntaxError: {exc}"


def status() -> None:
    lines = TASKS_FILE.read_text(encoding="utf-8").splitlines()
    pending = sum(1 for l in lines if l.startswith("- [ ]"))
    done = sum(1 for l in lines if l.startswith("- [x]"))
    print(f"Tasks: {pending} pending, {done} completed")


def _run_opencode(task_prompt: str, target: Path, timeout: int = 90) -> bool:
    """Let opencode handle the task — it writes the file itself. Returns True if target was created/updated."""
    mtime_before = target.stat().st_mtime if target.exists() else None
    try:
        subprocess.run(
            ["opencode", "run", task_prompt],
            timeout=timeout, cwd=DIRECTOR_DIR,
            capture_output=True,  # stdout is prose — we only care about the file
        )
    except Exception as exc:
        _log(f"opencode failed: {exc}")
        return False
    if target.exists():
        mtime_after = target.stat().st_mtime
        if mtime_before is None or mtime_after != mtime_before:
            return True
    return False


def _register_watchdog() -> None:
    state_file = DIRECTOR_DIR / "boss-system" / "watchdog_state.json"
    import json
    import os
    try:
        if state_file.exists():
            state = json.loads(state_file.read_text(encoding="utf-8"))
        else:
            state = {}
    except Exception:
        state = {}
    state["selfbuild"] = {
        "pid": os.getpid(),
        "log": "boss-system/logs/selfbuild.log",
        "last_cmd": [sys.executable, __file__] + sys.argv[1:]
    }
    try:
        state_file.write_text(json.dumps(state, indent=2), encoding="utf-8")
    except Exception:
        pass


def run_build() -> None:
    import model_pool  # noqa: PLC0415
    _register_watchdog()

    lines = TASKS_FILE.read_text(encoding="utf-8").splitlines()
    tasks = _pending_tasks(lines)
    total = len(tasks)
    completed = 0

    for idx, task in tasks:
        print(f"\nRUNNING: {task}")
        _log(f"RUNNING: {task}")

        target = _parse_target_path(task)
        if target is None:
            result = "SKIP: could not parse target path from task"
            print(result)
            _log(result)
            continue

        target.parent.mkdir(parents=True, exist_ok=True)

        # Try opencode first — it writes files directly (agentic)
        wrote = _run_opencode(task, target, timeout=90)
        if wrote:
            _log("SOURCE: opencode (qwen default)")
        else:
            # Fall back to model_pool: generate code and write it ourselves
            _log("opencode did not produce target — falling back to model_pool")
            code_prompt = (
                f"Write a complete, working Python file for the following task.\n"
                f"Output ONLY the Python code — no explanation, no markdown fences.\n\n"
                f"Task: {task}"
            )
            try:
                raw_code = model_pool.generate(
                    code_prompt,
                    system="You are a senior Python developer. Output only code.",
                )
                code = _extract_code(raw_code)
                target.write_text(code, encoding="utf-8")
                _log("SOURCE: model_pool")
            except Exception as exc:
                result = f"ERROR generating code: {exc}"
                print(result)
                _log(result)
                if "Needs user approval" in result:
                    print(f"PAUSED — needs approval: {task}")
                    break
                continue

        ok, check_msg = _syntax_ok(target)
        result = f"WROTE {target} — {check_msg}"
        print(result)
        _log(f"RESULT: {task}\n{result}\n---")

        if not ok:
            _log(f"SYNTAX FAIL — skipping mark-done for: {task}")
            continue

        lines[idx] = lines[idx].replace("- [ ]", "- [x]", 1)
        TASKS_FILE.write_text("\n".join(lines) + "\n", encoding="utf-8")
        completed += 1

    print(f"\nDONE — {total} tasks, {completed} completed")
    _log(f"DONE — {total} tasks, {completed} completed")


def main() -> None:
    global TASKS_FILE
    parser = argparse.ArgumentParser(description="Boss System self-build runner")
    parser.add_argument("--status", action="store_true", help="Print task counts and exit")
    parser.add_argument("--tasks", default=str(TASKS_FILE), metavar="PATH",
                        help="Tasks file to process (default: TASKS.md)")
    args = parser.parse_args()
    if args.tasks != str(TASKS_FILE):
        TASKS_FILE = Path(args.tasks)
    if args.status:
        status()
    else:
        run_build()


if __name__ == "__main__":
    main()
