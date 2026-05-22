"""Self‑Healing Compile & Test Loops (SOTA‑7).
Implements:
* `TracebackParser` – parses Python tracebacks into a structured dict.
* `SelfHealingExecutor` – runs a command, on failure parses the traceback, generates a simple
  patch (currently a naive fix for `SyntaxError` by inserting a `pass` statement),
  applies the patch, and retries up to a configurable limit.
"""

import re
import json
import subprocess
import uuid
from pathlib import Path
from typing import Dict, Any, Optional

# ---------------------------------------------------------------------
# TracebackParser – extracts error details from a Python traceback
# ---------------------------------------------------------------------

class TracebackParser:
    _PYTHON_TRACE_RE = re.compile(
        r'File "(?P<file_path>.+?)", line (?P<line_number>\d+).*?\n(?P<code_line>.*)\n(?P<error_type>\w+Error): (?P<message>.+)'
    , re.DOTALL)

    def parse_error(self, raw_output: str, exit_code: int) -> Dict[str, Any]:
        """Parse a Python traceback (or any stderr) and return a structured dict.
        If parsing fails, returns a generic error description.
        """
        match = self._PYTHON_TRACE_RE.search(raw_output)
        if not match:
            return {
                "file_path": None,
                "line_number": None,
                "error_type": "Unknown",
                "message": raw_output.strip(),
                "context_snippet": None,
            }
        return {
            "file_path": match.group('file_path'),
            "line_number": int(match.group('line_number')),
            "error_type": match.group('error_type'),
            "message": match.group('message'),
            "context_snippet": match.group('code_line').strip(),
        }

# ---------------------------------------------------------------------
# SelfHealingExecutor – runs a command and attempts to heal failures
# ---------------------------------------------------------------------

class SelfHealingExecutor:
    def __init__(self, max_retries: int = 3):
        self.max_retries = max_retries
        self.parser = TracebackParser()

    def _run(self, cmd: str) -> Dict[str, Any]:
        try:
            completed = subprocess.run(
                cmd,
                shell=True,
                capture_output=True,
                text=True,
                timeout=30,
            )
            return {
                "exit_code": completed.returncode,
                "stdout": completed.stdout,
                "stderr": completed.stderr,
                "output": completed.stdout + completed.stderr,
            }
        except Exception as exc:
            return {
                "exit_code": -1,
                "stdout": "",
                "stderr": str(exc),
                "output": str(exc),
            }

    def _apply_simple_patch(self, error_info: Dict[str, Any]) -> bool:
        """Apply a minimal fix for common SyntaxError patterns.
        Currently only inserts a ``pass`` statement on the offending line.
        Returns ``True`` if a patch was applied.
        """
        if error_info.get("error_type") != "SyntaxError" or not error_info.get("file_path"):
            return False
        file_path = Path(error_info["file_path"]).resolve()
        if not file_path.is_file():
            return False
        try:
            lines = file_path.read_text().splitlines()
            idx = error_info.get("line_number", 1) - 1
            # Insert a pass statement indented to the same level as the target line
            indent_match = re.match(r"^(\s*)", lines[idx])
            indent = indent_match.group(1) if indent_match else ""
            lines.insert(idx + 1, f"{indent}pass")
            file_path.write_text("\n".join(lines) + "\n")
            return True
        except Exception:
            return False

    def run_with_healing(self, target_command: str, max_retries: Optional[int] = None) -> Dict[str, Any]:
        """Execute ``target_command``; on failure attempt up to ``max_retries`` patches.
        The method returns the final execution dict (including ``exit_code`` and ``output``).
        """
        attempts = 0
        limit = max_retries if max_retries is not None else self.max_retries
        while attempts < limit:
            result = self._run(target_command)
            if result["exit_code"] == 0:
                return {**result, "retries": attempts}
            # Failure – try to parse and patch
            error_info = self.parser.parse_error(result["stderr"] or result["stdout"], result["exit_code"])
            patched = self._apply_simple_patch(error_info)
            attempts += 1
            if not patched:
                # No automatic fix possible – break to avoid endless loop
                break
        # Return the last result (failed) with retry count
        return {**result, "retries": attempts}

# ---------------------------------------------------------------------
# Helper for direct script execution (used by repair_node)
# ---------------------------------------------------------------------

def heal_and_run(command: str, max_retries: int = 3) -> Dict[str, Any]:
    executor = SelfHealingExecutor(max_retries=max_retries)
    return executor.run_with_healing(command)
