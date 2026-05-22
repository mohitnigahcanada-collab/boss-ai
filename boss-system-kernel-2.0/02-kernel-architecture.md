# Kernel Architecture

## Kernel Purpose

The Director kernel coordinates work. It does not perform all work itself.

The kernel should be small enough that it can always start, even when LangFlow, CrewAI, Torch, browser tooling, or office tools are broken.

## Kernel Responsibilities

1. Load mission.
2. Load BuilderBrain context.
3. Classify task.
4. Check risk.
5. Select execution route.
6. Write mission packet.
7. Spawn executor or call service.
8. Monitor logs.
9. Summarize result.
10. Save lesson.

## Kernel State

Minimum state:

```python
{
    "task_id": str,
    "user_task": str,
    "mission": str,
    "context": dict,
    "route": dict,
    "risk": str,
    "approved": bool,
    "executor": str,
    "result": str,
    "lesson": dict,
}
```

## Execution Loop

1. Boss submits task.
2. Director reads `missions/current.md`.
3. Director calls BuilderBrain:
   - context pack
   - risk proposal
4. Director routes:
   - direct Director command
   - Codex office
   - agy office
   - OpenCode office
   - LangFlow service
   - CrewAI service
5. Director writes a mission packet to `boss-system/missions/current.md` or a task-specific file.
6. Director starts executor.
7. Executor writes logs.
8. Director reads logs and extracts final result.
9. Director writes report.
10. Director saves lesson to BuilderBrain.

## Routing Decision

Router should return more than an office name.

Required route shape:

```json
{
  "office": "codex",
  "model": "gpt-5.5",
  "mode": "coding",
  "timeout": 3600,
  "risk": "medium",
  "required_capabilities": ["filesystem", "tests"],
  "fallback_chain": ["agy", "opencode"],
  "approval_required": false,
  "reason": "Complex code implementation with tests."
}
```

## Health Gate

Before execution, Director checks:

- Disk free.
- BuilderBrain reachable.
- Required command available.
- Required service reachable.
- Log directory writable.
- Mission file writable.
- Risk acceptable.

If health gate fails, Director should either:

- Use fallback route.
- Continue with warning if safe.
- Ask Boss if risk is high.

## Failure Handling

Failure should not collapse the system.

Examples:

- BuilderBrain down: continue with warning and save local lesson.
- LangFlow down: route to office directly.
- CrewAI missing: use Codex or agy directly.
- Office command missing: try fallback office.
- Disk low: refuse heavy install and ask Boss.
- High risk: pause for approval.

## Kernel Size Rule

The kernel should stay small.

If a feature requires large dependencies, it becomes a service or office capability, not a kernel dependency.

