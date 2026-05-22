# Implementation Spec

## New Behavior

Serious tasks go through a local mission package:

```text
user goal
-> BuilderBrain context
-> optional Brave/current research
-> mission folder
-> OpenCode execution from mission.md
-> provider audit
-> judge
-> optional repair once
-> result + scores
```

Simple tasks bypass mission creation:

```text
pwd, ls, date, echo, whoami, health/status checks
```

## Mission Folder Shape

For every serious task:

```text
boss-system/missions/<mission_id>/
  mission.md
  acceptance.md
  plan.md
  research.md
  execution.md
  audit.md
  result.md
  scores.json
```

`mission_id` should be stable and sortable:

```text
YYYYMMDD-HHMMSS-short-slug
```

## Suggested Modules

Implement with narrow modules. Names may be adjusted only if the surrounding code clearly requires it.

- `mission_compiler.py`
  - creates mission folders
  - writes mission files
  - decides simple vs serious
  - builds OpenCode handoff prompt

- `research_panel.py`
  - loads BuilderBrain context first
  - uses Brave for fresh research when needed
  - uses model_pool providers for compact research summaries

- `audit_panel.py`
  - asks cheap providers to review executor output
  - asks high-value reviewers only when configured/manual
  - writes `audit.md`

- `result_judge.py`
  - returns PASS, FAIL, or UNCERTAIN
  - decides if one repair pass is needed
  - writes `result.md`

- `provider_scores.py`
  - appends JSONL score records
  - writes per-mission `scores.json`
  - reports provider usefulness by task type

## Director Integration

Patch Director narrowly:

- Before execution, classify task as simple or serious.
- Simple tasks keep current path.
- Serious tasks call mission compiler.
- OpenCode receives a prompt like:

```text
Read and execute this mission:
/home/mohit/Desktop/director/boss-system/missions/<mission_id>/mission.md

Write execution notes to:
/home/mohit/Desktop/director/boss-system/missions/<mission_id>/execution.md
```

- After OpenCode returns, call audit and judge.
- If judge returns FAIL, run one repair pass using `audit.md`.
- Save final result and score data.

## Research Rules

Use BuilderBrain first for every serious task:

```text
GET /status
POST context endpoint if available
```

If BuilderBrain context endpoints fail, record the failure in `research.md` and continue.

Use Brave API only when the task needs current facts, docs, external research, market/news/tool info, or unfamiliar libraries.

Use GNOME Keyring through existing helpers. Never write keys into files.

## Audit Rules

Audit should check:

- Did the executor answer the task?
- Were expected files changed?
- Were tests run when code changed?
- Is there evidence, not just claims?
- Did output contain CLI meta-analysis or irrelevant text?
- Did it touch forbidden files?
- Is the result safe to present to Boss?

## Repair Rules

Only one automatic repair pass in v1.

Repair prompt must point OpenCode to:

- original `mission.md`
- `acceptance.md`
- `audit.md`
- exact failed criteria

If repair fails, report UNCERTAIN or FAIL honestly.

