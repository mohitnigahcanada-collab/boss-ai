# SOTA Specification: Self-Healing Compile & Test Loops

## 1. Objective
Enable agent executors to autonomously run test frameworks (pytest, npm test), parse compiler/linter/runtime errors, frame the failures back to an LLM context, generate targeted patches, and verify the corrections inside isolated sandboxes before final check-in.

## 2. Technical Architecture
```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> ExecutingTask : User Request
    ExecutingTask --> VerificationPhase : Generate/Modify Code
    VerificationPhase --> CodeValid : Exit Code 0 (Lint/Test Passes)
    VerificationPhase --> CaptureFailure : Exit Code != 0 (Crash/Failure)
    CaptureFailure --> LLMPatchGeneration : Traceback + Code Context
    LLMPatchGeneration --> ApplyPatch : Surgical Code Edit
    ApplyPatch --> VerificationPhase : Re-run Tests
    CodeValid --> [*]
    CaptureFailure --> MaxRetriesExceeded : Loop Counter >= Threshold
    MaxRetriesExceeded --> FailState : Report to User
    FailState --> [*]
```

## 3. Detailed Healing Lifecycle

1. **Task Execution**: Agent edits code in workspace.
2. **Command Interception**: The platform executes testing/linting commands (`npm run typecheck`, `pytest`, etc.) via a subprocess wrapper.
3. **Failure Isolation**: If exit code is non-zero, the platform catches stderr/stdout and extracts relevant stack traces, file paths, line numbers, and error messages.
4. **Prompt Formulation**: The traceback, broken code block, and context are packaged into a structured system prompt asking for a high-precision, surgical patch.
5. **Patch Verification**: The replacement patch is written to the sandbox filesystem.
6. **Re-run Gate**: The test suite runs again. If successful, state is saved; if not, loop count increases, repeating up to `MaxRetries`.

## 4. API & Schema Protocols

### Core Interfaces
```python
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional

class TracebackParser(ABC):
    @abstractmethod
    def parse_error(self, raw_output: str, exit_code: int) -> Dict[str, Any]:
        """Parses raw stderr/stdout to return structured error attributes:
        {
            "file_path": str,
            "line_number": int,
            "error_type": str,
            "message": str,
            "context_snippet": Optional[str]
        }
        """
        pass

class SelfHealingExecutor(ABC):
    @abstractmethod
    def run_with_healing(self, target_command: str, max_retries: int = 3) -> Dict[str, Any]:
        """Executes a target command. If it fails, initiates the self-healing loop
        using the traceback parser and the code patch agent up to max_retries.
        """
        pass
```

### Self-Healing Prompt Context Schema (JSON Payload)
When an agent is invoked to heal a compiler error, it must be provided with this exact JSON structure:
```json
{
  "command_attempted": "pytest tests/test_api.py",
  "exit_code": 1,
  "error_summary": {
    "file_path": "/workspace/app/api.py",
    "line_number": 42,
    "error_class": "KeyError",
    "message": "'api_key' key not found in config dictionary"
  },
  "raw_traceback": "Traceback (most recent call last):\n  File \"tests/test_api.py\", line 15, in test_auth\n    response = client.get('/status')\n  File \"/workspace/app/api.py\", line 42, in get_status\n    key = config['api_key']\nKeyError: 'api_key'",
  "file_state_context": {
    "file_path": "/workspace/app/api.py",
    "snippet": "38: def get_status():\n39:     \"\"\"Retrieves config status metadata.\"\"\"\n40:     global config\n41:     # FIXME: config dict might be uninitialized\n42:     key = config['api_key']\n43:     return {'status': 'authorized' if key else 'unauthorized'}"
  }
}
```

## 5. Verification & Acceptance Criteria
- [ ] Any test script containing syntax errors or basic type check violations must be fixed automatically within 2 self-healing cycles.
- [ ] Programmatic loops must never exceed `max_retries` (hard capped at 3 default) to prevent runaway LLM execution costs.
- [ ] Safe-state recovery: If all retries fail, files are reverted back to their git pre-attempt state, raising a clean runtime error.
