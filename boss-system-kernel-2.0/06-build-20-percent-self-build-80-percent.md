# Build 20 Percent So The System Builds The Other 80 Percent

## Core Strategy

Manually build only the stable minimum kernel.

Then use that kernel to assign, monitor, verify, and learn from the remaining work.

The system becomes useful before it is complete.

## The 20 Percent Humans/Codex Build First

The bootstrap layer must be reliable.

Required 20 percent:

1. Mission system.
2. Director kernel.
3. BuilderBrain client.
4. Router.
5. Office spawner.
6. Log reader.
7. Health checker.
8. Report writer.
9. Lesson saver.
10. Capability registry.

These pieces do not need LangFlow or CrewAI.

They need to be stable enough to run work through Codex, agy, and OpenCode.

## The 80 Percent The System Can Build

Once the kernel works, it can assign offices to build:

- LangFlow flows.
- CrewAI adapters.
- web dashboard.
- better routing prompts.
- office-specific tool packs.
- report dashboards.
- deployment scripts.
- test suites.
- documentation.
- BuilderBrain upgrades.
- MCP integrations.
- plugin system.

## Self-Build Loop

The loop:

1. Boss defines next objective.
2. Director reads mission and BuilderBrain.
3. Director routes to office.
4. Office builds a small artifact.
5. Director verifies artifact.
6. Director saves lesson.
7. Director updates mission/report.
8. Repeat.

## Minimum Self-Build Example

Mission:

"Build healthcheck.py for Boss System."

Director:

- loads context
- routes to Codex
- writes mission packet
- spawns Codex
- reads log
- runs `python healthcheck.py`
- saves lesson

Result:

The system now has a health checker that helps all future tasks.

## Self-Build Guardrails

The system must not blindly build everything.

Guardrails:

- high-risk actions need Boss approval
- destructive commands blocked unless explicit
- disk checks before installs
- tests before done
- reports after every task
- fallback route if an office fails
- no dependency added to kernel without reason

## Autonomy Ladder

### Level 0: Manual

Boss asks Codex directly.

### Level 1: Director Assisted

Director routes task and records lessons.

### Level 2: Office Delegation

Director writes mission packets and offices execute.

### Level 3: Multi-Step Missions

Director breaks a mission into tasks and assigns offices.

### Level 4: Self-Improving System

Director identifies missing capabilities, proposes improvements, asks approval, builds them, and saves lessons.

### Level 5: Production Boss System

Boss gives business/product goals. The system plans, builds, verifies, reports, and asks only for important approvals.

## What Not To Automate Early

Do not automate:

- system package installs
- destructive cleanup
- production deployment
- secret changes
- large GPU/CUDA installs
- database migrations

These need explicit Boss approval until the risk system is proven.

## Practical First Self-Build Targets

1. `healthcheck.py`
2. `capabilities.py`
3. `reports/` writer
4. safer `office_spawner.py`
5. mission packet generator
6. local lesson fallback when BuilderBrain is down
7. smoke test suite
8. LangFlow service adapter
9. CrewAI service adapter
10. dashboard

## Success Definition

The system is succeeding when each improvement makes the next improvement easier, safer, and more automated.

