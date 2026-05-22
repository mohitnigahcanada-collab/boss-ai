"""Self‑Healing Compile & Test Loops with LLM and Sandbox (SOTA‑7).
Supercharged to run compilation inside the Docker SandboxExecutor and generate
intelligent code patches via the senior model pool.
"""
import re
import os
import subprocess
from pathlib import Path
from typing import Dict, Any, Optional

from sandbox_executor import SandboxExecutor
from static_linter import lint_code

class TracebackParser:
    _PYTHON_TRACE_RE = re.compile(
        r'File "(?P<file_path>.+?)", line (?P<line_number>\d+).*?\n(?P<code_line>.*)\n(?P<error_type>\w+Error): (?P<message>.+)'
    , re.DOTALL)

    def parse_error(self, raw_output: str, exit_code: int) -> Dict[str, Any]:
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

class SelfHealingExecutor:
    def __init__(self, max_retries: int = 3):
        self.max_retries = max_retries
        self.parser = TracebackParser()
        try:
            self.sandbox = SandboxExecutor()
        except Exception:
            self.sandbox = None

    def _run_isolated(self, file_path: Path) -> Dict[str, Any]:
        """Run the python script inside the isolated Docker sandbox if available, or fall back locally."""
        code = file_path.read_text(encoding="utf-8")
        if self.sandbox:
            res = self.sandbox.run_code_isolated(code)
            return {
                "exit_code": res["exit_code"],
                "stdout": res["stdout"],
                "stderr": res["stderr"],
                "output": f"{res['stdout']}\n{res['stderr']}",
            }
        
        # Local fallback if Docker is unavailable
        try:
            completed = subprocess.run(
                ["python", str(file_path)],
                capture_output=True,
                text=True,
                timeout=60,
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

    def _apply_llm_patch(self, file_path: Path, error_message: str, original_code: str) -> bool:
        """Use the senior model pool to generate a clean, bug-free, corrected version of the code."""
        import model_pool
        from selfbuild import _extract_code

        prompt = f"""
The following Python script failed execution/compilation with this error:
---
{error_message}
---

Here is the source code:
---
{original_code}
---

Please analyze the error traceback, find the bug (e.g., SyntaxError, missing imports, incorrect logic, undef names), and output a 100% correct, working version of the Python script.
Keep all original functionality and docstrings intact, only correcting the error.

Output ONLY the full, complete corrected Python code inside a single markdown python code block (```python ... ```). Do not include any explanations, warnings, or preamble.
"""
        try:
            raw_response = model_pool.generate(
                prompt,
                system="You are an elite senior developer. Output only the corrected Python code inside a fenced code block."
            )
            corrected = _extract_code(raw_response)
            if corrected and corrected.strip() != original_code.strip():
                file_path.write_text(corrected, encoding="utf-8")
                return True
        except Exception as exc:
            print(f"LLM Self-Healing failed: {exc}")
        return False

    def run_with_healing(self, target_command: str, max_retries: Optional[int] = None) -> Dict[str, Any]:
        """Execute and heal compilation/execution failures inside sandbox environment."""
        attempts = 0
        limit = max_retries if max_retries is not None else self.max_retries
        normalized = " ".join(target_command.strip().split())

        # For module invocations (e.g. python -m py_compile ...), run directly.
        # Executing a single extracted file in isolation breaks imports.
        if " -m " in f" {normalized} ":
            try:
                completed = subprocess.run(
                    target_command,
                    shell=True,
                    capture_output=True,
                    text=True,
                    timeout=60,
                )
                return {
                    "exit_code": completed.returncode,
                    "stdout": completed.stdout,
                    "stderr": completed.stderr,
                    "output": completed.stdout + completed.stderr,
                    "retries": 0,
                }
            except Exception as exc:
                return {
                    "exit_code": -1,
                    "stdout": "",
                    "stderr": str(exc),
                    "output": str(exc),
                    "retries": 0,
                }

        # Parse target file from command if possible (e.g., 'python script.py' or 'python -m py_compile script.py')
        target_file = None
        parts = target_command.split()
        for p in parts:
            if p.endswith(".py"):
                path = Path(p).resolve()
                if path.is_file():
                    target_file = path
                    break
        
        if not target_file:
            # Fall back to generic shell execution if no specific Python file detected
            try:
                completed = subprocess.run(target_command, shell=True, capture_output=True, text=True, timeout=30)
                return {
                    "exit_code": completed.returncode,
                    "stdout": completed.stdout,
                    "stderr": completed.stderr,
                    "output": completed.stdout + completed.stderr,
                    "retries": 0,
                }
            except Exception as exc:
                return {
                    "exit_code": -1,
                    "stdout": "",
                    "stderr": str(exc),
                    "output": str(exc),
                    "retries": 0,
                }

        # Safe sandboxed healing loop
        while attempts < limit:
            result = self._run_isolated(target_file)
            
            # Run our premium static linter to catch additional latent bugs
            lint_res = lint_code(target_file.read_text(encoding="utf-8"))
            
            if result["exit_code"] == 0 and lint_res["success"]:
                return {**result, "retries": attempts, "lint": lint_res}
            
            # Gather failure description
            error_msg = result["output"]
            if not lint_res["success"]:
                error_msg += f"\nStatic Lint Failures:\n" + "\n".join(lint_res["errors"])
                
            original_code = target_file.read_text(encoding="utf-8")
            
            # Apply LLM correction patch
            patched = self._apply_llm_patch(target_file, error_msg, original_code)
            attempts += 1
            if not patched:
                break
                
        # Return final execution state
        return {**result, "retries": attempts}

def heal_and_run(command: str, max_retries: int = 3) -> Dict[str, Any]:
    executor = SelfHealingExecutor(max_retries=max_retries)
    return executor.run_with_healing(command)
