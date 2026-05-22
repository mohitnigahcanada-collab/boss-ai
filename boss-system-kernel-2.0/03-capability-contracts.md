# Capability Contracts

## Why Contracts Matter

The Boss System should depend on stable contracts, not fragile package imports.

Director should not care whether a capability is implemented by:

- Python.
- Node.
- Docker.
- CLI command.
- MCP server.
- LangFlow flow.
- CrewAI process.

Director only cares that it can ask for health, run work, read status, read logs, and get a result.

## Standard Capability Interface

Every capability should expose these operations:

```text
health() -> HealthResult
run(task, context, options) -> JobHandle
status(job_id) -> JobStatus
logs(job_id) -> str
result(job_id) -> Result
```

## HealthResult

```json
{
  "name": "langflow",
  "available": true,
  "mode": "http",
  "endpoint": "http://localhost:7860",
  "version": "unknown",
  "notes": []
}
```

## JobHandle

```json
{
  "job_id": "2026-05-21T160000Z-langflow-research",
  "capability": "langflow",
  "log_file": "/home/mohit/Desktop/director/boss-system/logs/langflow.log",
  "status": "running"
}
```

## Result

```json
{
  "ok": true,
  "summary": "Task completed.",
  "artifacts": [],
  "log_file": "...",
  "what_worked": "...",
  "what_failed": ""
}
```

## Capability Types

### BuilderBrain

Contract:

- `get_context(task)`
- `propose_task(task)`
- `save_lesson(task, result, what_worked, what_failed)`
- `status()`

Failure mode:

- Continue with warning.
- Save local fallback lesson file.

### Office Executor

Contract:

- `spawn_office(office_name, task, model, flags)`
- `wait_for_log_result(log_file, timeout)`

Supported offices:

- `codex`
- `agy`
- `opencode`

Failure mode:

- Try fallback office.
- Report logs.

### LangFlow

Contract:

- `health()`
- `run_flow(flow_id, inputs)`

Endpoint:

- `http://localhost:7860`

Failure mode:

- Route directly to office.

### CrewAI

Contract:

- `health()`
- `run_team(task, agents, context)`

Failure mode:

- Route to single office.

### Shell / Local Tooling

Contract:

- command exists
- command can run in expected cwd
- command logs output
- command has timeout

Failure mode:

- Do not repeat the same failed command more than twice.
- Change strategy or ask Boss.

## Plugin Registry

Director should have a capability registry:

```python
CAPABILITIES = {
    "builderbrain": BuilderBrainCapability(),
    "codex": OfficeCapability("codex"),
    "agy": OfficeCapability("agy"),
    "opencode": OfficeCapability("opencode"),
    "langflow": LangFlowCapability(),
    "crewai": CrewAICapability(),
}
```

This allows new capabilities without rewriting the Director loop.

