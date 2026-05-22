# SOTA Specification: Secure Execution Sandboxes & MicroVMs

## 1. Objective
Protect local host environments from execution leakage, environment variable leakage, and command injection attacks by wrapping all tool/agent runs inside isolated ephemeral Docker containers or gVisor microVMs.

## 2. Security Bounds
- **Filesystem Isolation**: Code run can only read/write to a mounted sandbox scratch directory (e.g., `/workspace`).
- **Network Control**: Read-only or full access options configured strictly via Docker bridge network rules.
- **Process Boundaries**: Agent processes are capped at 512MB RAM and 1 CPU core to prevent denial-of-service (DoS) loops.

## 3. Container Isolation Design
```
 [Host Machine]
   └── [Docker Engine / gVisor Runtime]
         └── [Ephemeral Agent Container] (Mounted Workspace, Network Restricted)
               └── [Executed User Code]
```

## 4. Python Container Executor Template

```python
import subprocess
from pathlib import Path
from typing import Dict, Any

class SandboxExecutor:
    def __init__(self, workspace_dir: Path):
        self.workspace_dir = workspace_dir
        self.workspace_dir.mkdir(parents=True, exist_ok=True)
        # Verify docker is installed
        subprocess.run(["docker", "--version"], capture_output=True, check=True)

    def run_code_isolated(self, python_code: str, timeout: int = 15) -> Dict[str, Any]:
        """Writes code to scratch workspace and executes it inside isolated Python Docker container."""
        # 1. Write file to workspace mount
        script_file = self.workspace_dir / "isolated_script.py"
        script_file.write_text(python_code, encoding="utf-8")
        
        # 2. Run inside restricted environment
        docker_cmd = [
            "docker", "run", "--rm",
            "-v", f"{self.workspace_dir}:/workspace",
            "-w", "/workspace",
            "--network", "none",            # Restrict network access by default
            "--memory", "512m",             # Prevent memory leaks
            "--cpus", "1.0",                # Restrict CPU
            "python:3.11-slim",
            "python", "isolated_script.py"
        ]
        
        try:
            res = subprocess.run(
                docker_cmd,
                capture_output=True,
                text=True,
                timeout=timeout
            )
            return {
                "exit_code": res.returncode,
                "stdout": res.stdout,
                "stderr": res.stderr,
                "status": "completed" if res.returncode == 0 else "failed"
            }
        except subprocess.TimeoutExpired:
            return {
                "exit_code": -1,
                "stdout": "",
                "stderr": "TIMEOUT: Script exceeded execution limit",
                "status": "timeout"
            }
```

## 5. Verification & Acceptance Criteria
- [ ] Isolation prevents accessing host `/etc/passwd` or host system environment keys.
- [ ] Network restriction disables external pings/lookups unless explicitly authorized.
- [ ] Memory limits enforce direct termination when exceeding 512MB parameters.
