"""Secure Sandbox Executor (SOTA‑5).
Runs arbitrary Python code inside an isolated Docker container.
* Workspace is ``boss-system/sandbox`` mounted at ``/workspace``.
* Container: ``python:3.11-slim`` with ``--network none``, ``--memory 512m``, ``--cpus 1``.
* Returns a dict with ``exit_code``, ``stdout``, ``stderr``, and ``status``.
"""

import subprocess
import uuid
from pathlib import Path
from typing import Dict, Any

class SandboxExecutor:
    def __init__(self, workspace_dir: Path = None):
        if workspace_dir is None:
            workspace_dir = Path(__file__).resolve().parent / "boss-system" / "sandbox"
        self.workspace = workspace_dir.expanduser().resolve()
        self.workspace.mkdir(parents=True, exist_ok=True)
        # Verify Docker is available (will raise if not)
        subprocess.run(["docker", "--version"], capture_output=True, check=True)

    def run_code_isolated(self, python_code: str, timeout: int = 15) -> Dict[str, Any]:
        """Write *python_code* to a temporary file and execute it in a Docker container.
        Returns a dict containing ``exit_code``, ``stdout``, ``stderr`` and ``status``.
        """
        script_path = self.workspace / f"script_{uuid.uuid4().hex}.py"
        script_path.write_text(python_code, encoding="utf-8")
        docker_cmd = [
            "docker", "run", "--rm",
            "-v", f"{self.workspace}:/workspace",
            "-w", "/workspace",
            "--network", "none",
            "--memory", "512m",
            "--cpus", "1",
            "python:3.11-slim",
            "python", script_path.name,
        ]
        try:
            result = subprocess.run(
                docker_cmd,
                capture_output=True,
                text=True,
                timeout=timeout,
            )
            return {
                "exit_code": result.returncode,
                "stdout": result.stdout,
                "stderr": result.stderr,
                "status": "completed" if result.returncode == 0 else "failed",
            }
        except subprocess.TimeoutExpired:
            return {
                "exit_code": -1,
                "stdout": "",
                "stderr": "TIMEOUT",
                "status": "timeout",
            }
        finally:
            # Clean up script file regardless of outcome
            try:
                script_path.unlink()
            except Exception:
                pass

# Simple CLI for manual testing
if __name__ == "__main__":
    import sys
    code = sys.stdin.read()
    executor = SandboxExecutor()
    res = executor.run_code_isolated(code)
    print(res)
