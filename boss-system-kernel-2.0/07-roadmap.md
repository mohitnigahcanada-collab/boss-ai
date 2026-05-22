# Roadmap

## Phase 0: Stabilize Current State

Status: mostly done.

Tasks:

- Keep `~/Desktop/director/.venv` as Director kernel env.
- Keep `~/langgraph-env` clean.
- Keep disk above 10 GB free.
- Keep running AI processes alive.
- Document current system state.

Done when:

- Director imports.
- Dependency checks pass.
- BuilderBrain is reachable or has documented fallback.

## Phase 1: Mission System

Tasks:

- Make `missions/current.md` a focused mission packet.
- Keep `ARCHITECTURE.md` as blueprint.
- Add report folder.
- Add mission report template.

Done when:

- Offices can read one file and know exactly what to do.

## Phase 2: Health Checker

Build `healthcheck.py`.

Checks:

- disk free
- Python env
- BuilderBrain status
- command availability for `codex`, `agy`, `opencode`, `wezterm`
- log paths
- mission paths
- LangFlow status
- CrewAI status

Done when:

- `python healthcheck.py` returns clear pass/warn/fail output.

## Phase 3: Capability Registry

Build `capabilities.py`.

Capabilities:

- BuilderBrain
- Codex office
- agy office
- OpenCode office
- LangFlow
- CrewAI

Done when:

- Director can ask every capability for health.
- Missing capabilities degrade cleanly.

## Phase 4: Director Smoke Test

Run a harmless direct task.

Example:

```text
Summarize the current mission and write a short report.
```

Done when:

- context fetched
- route selected
- result created
- lesson saved or fallback lesson written

## Phase 5: Office Smoke Tests

Run harmless office tasks.

Examples:

- Codex: inspect a file and summarize it.
- agy: research architecture options from local docs.
- OpenCode: run a quick file listing.

Done when:

- each office log is created
- Director can read each result
- failure fallback works

## Phase 6: LangFlow Service

Install/run LangFlow separately.

Preferred:

- dedicated env
- no Director env pollution
- no CUDA/Torch unless approved

Done when:

- `http://localhost:7860` responds
- `langflow_client.py` can call a test flow or report a clear missing-flow error

## Phase 7: CrewAI Service

Install/run CrewAI separately only if needed.

Done when:

- CrewAI adapter can run a small team task
- Director can route to it
- failure does not affect kernel

## Phase 8: Self-Build Mode

Use the Boss System to improve itself.

Targets:

- dashboard
- better reports
- better risk scoring
- flow generation
- office-specific prompts
- deployment helpers

Done when:

- Boss gives one high-level improvement goal
- Director decomposes it
- offices execute
- Director verifies and saves lessons

## Phase 9: Production Hardening

Tasks:

- structured logs
- task IDs
- retry/fallback policy
- approval gates
- local database for task history
- dashboard
- backup/restore
- security review

Done when:

- the system is safe for repeated daily use.

