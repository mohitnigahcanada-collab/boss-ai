# Mission: Upgrade Mission OS To Industry-Grade Agent Orchestration

You are OpenCode. You are the builder, not the judge.

Read all files in this folder before editing code:

```text
/home/mohit/Desktop/director/opencode-godlevel-mission/
```

## Objective

Upgrade the existing Mission OS so serious tasks are controlled by durable mission artifacts, state gates, isolated execution, validation, adversarial review, and learning.

## Do Not Rewrite Everything

Keep the current working core. Patch surgically.

Existing modules to improve:

- `director.py`
- `mission_compiler.py`
- `audit_panel.py`
- `result_judge.py`
- `provider_scores.py`
- `healthcheck.py`

Add new modules only where needed.

## New Capability

After implementation, the system must feel less dumb because it can:

- create a proper mission package
- collect context and research
- block weak specs before building
- run OpenCode in a controlled handoff
- validate expected outputs
- audit using independent reviewers
- reject shallow success claims
- repair once
- produce a final receipt
- learn which tool/provider helped

## Preservation Requirements

- Existing `healthcheck.py` passes.
- Existing `final_test.py` passes.
- Existing CLI/API/MCP/dashboard behavior is not broken.
- Simple shell tasks remain fast/direct.
- Existing mission folders are not deleted.
- Secrets remain in GNOME Keyring only.

