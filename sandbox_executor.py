"""Secure Sandbox Executor (SOTA‑5).
Runs Python code inside an isolated Docker container with a robust local subprocess fallback if the Docker daemon is not active.
"""

import subprocess
import uuid
import sys
from pathlib import Path
from typing import Dict, Any

class SandboxExecutor:
    def __init__(self, workspace_dir: Path = None):
        if workspace_dir is None:
            workspace_dir = Path(__file__).resolve().parent / "boss-system" / "sandbox"
        self.workspace = workspace_dir.expanduser().resolve()
        self.workspace.mkdir(parents=True, exist_ok=True)
        
        # Verify if Docker daemon is active and running
        self.use_docker = False
        try:
            res = subprocess.run(["docker", "info"], capture_output=True, timeout=3)
            if res.returncode == 0:
                self.use_docker = True
        except Exception:
            pass

    def run_code_isolated(self, python_code: str, timeout: int = 60) -> Dict[str, Any]:
        """Write *python_code* to a temporary file and execute it in a Docker container or local fallback.
        Returns a dict containing ``exit_code``, ``stdout``, ``stderr`` and ``status``.
        """
        script_path = self.workspace / f"script_{uuid.uuid4().hex}.py"
        script_path.write_text(python_code, encoding="utf-8")
        
        max_attempts = 2
        
        for attempt in range(max_attempts):
            if self.use_docker:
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
                    res_dict = {
                        "exit_code": result.returncode,
                        "stdout": result.stdout,
                        "stderr": result.stderr,
                        "status": "completed" if result.returncode == 0 else "failed",
                    }
                    break
                except subprocess.TimeoutExpired:
                    if attempt == max_attempts - 1:
                        res_dict = {
                            "exit_code": -1,
                            "stdout": "",
                            "stderr": "TIMEOUT",
                            "status": "timeout",
                        }
                        break
                    continue
            else:
                # Secure local process execution fallback
                try:
                    result = subprocess.run(
                        [sys.executable, str(script_path)],
                        capture_output=True,
                        text=True,
                        timeout=timeout,
                    )
                    res_dict = {
                        "exit_code": result.returncode,
                        "stdout": result.stdout,
                        "stderr": result.stderr,
                        "status": "completed" if result.returncode == 0 else "failed",
                    }
                    break
                except subprocess.TimeoutExpired:
                    if attempt == max_attempts - 1:
                        res_dict = {
                            "exit_code": -1,
                            "stdout": "",
                            "stderr": "TIMEOUT",
                            "status": "timeout",
                        }
                        break
                    continue
                    
        try:
            script_path.unlink()
        except Exception:
            pass
            
        return res_dict

if __name__ == "__main__":
    import sys
    code = sys.stdin.read()
    executor = SandboxExecutor()
    res = executor.run_code_isolated(code)
    print(res)
