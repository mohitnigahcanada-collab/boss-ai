# Mission System

## Purpose

Mission files turn Boss intent into executable packets for offices.

The system needs clear separation between:

- permanent architecture
- current mission
- per-task mission packets
- reports
- learned memory

## File Roles

### `ARCHITECTURE.md`

Permanent blueprint.

It explains:

- vision
- offices
- services
- long-term design
- build stages

It should not be treated as the current executable task.

### `boss-system/missions/current.md`

Current active mission.

It should be short, focused, and executable.

It should contain:

- objective
- constraints
- current task list
- done criteria
- allowed tools
- forbidden actions

### `boss-system/missions/2.0.md`

Next-phase mission.

This is the current clean plan for turning the Boss System into a resilient local AI operating system.

### Reports

Reports should record what happened.

Examples:

- `CODEX_BUILD_REPORT.md`
- `AGY_BUILD_REPORT.md`
- future `MISSION_2_REPORT.md`

Reports are for history, not live task execution.

### BuilderBrain

BuilderBrain is long-term learned memory.

It should receive:

- task
- result
- what worked
- what failed
- risk notes
- future recommendation

## Mission Packet Template

```markdown
# Mission: <name>

## Objective

One clear objective.

## Context

Short context. Link architecture/report files instead of pasting huge content.

## Constraints

- Do not stop AI processes.
- Keep 10 GB disk free.
- Use isolated envs.
- Ask Boss for high-risk actions.

## Tasks

1. Task one.
2. Task two.
3. Task three.

## Done Criteria

- Check one.
- Check two.
- Check three.

## Report Path

Write final report to `...`.
```

## Why This Matters

If `current.md` contains the whole architecture, offices may confuse the long-term blueprint with the immediate job.

The Director should feed offices mission packets, not the whole universe.

