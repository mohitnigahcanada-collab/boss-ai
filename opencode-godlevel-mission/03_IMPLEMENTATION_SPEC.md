# Implementation Spec

## Non-Negotiable Quality Bar

The current implementation passes basic checks but is too shallow. This mission is specifically to remove shallow/fake success.

Do not implement placeholders that always pass.

Treat `09_INDUSTRY_GRADE_RULEBOOK.md` and `10_DEFINITION_OF_DONE.md` as binding acceptance documents.

The following are explicitly forbidden:

- audit based only on `"error" in output`
- judge based only on whether `audit.md` contains `pass`
- empty `result.md`
- empty `receipt.md`
- scores that only contain `mission_id`, `task_type`, and `verification`
- claiming provider audit happened when no provider was called
- claiming tests passed without command output

## 1. Task Board State

Add a lightweight local task board under:

```text
boss-system/mission-board/
```

Each serious task gets a JSON state file:

```json
{
  "mission_id": "...",
  "state": "new",
  "task": "...",
  "created_at": "...",
  "updated_at": "...",
  "current_gate": "context",
  "blocking_reason": ""
}
```

Allowed states:

```text
new
context_loaded
researched
specced
design_review_passed
building
validating
audit_passed
audit_failed
repairing
done
blocked
```

Do not mark `done` unless all required gates pass.

## 2. Mission Folder Upgrade

Each serious mission folder must contain:

```text
mission.md
acceptance.md
plan.md
research.md
design_review.md
execution.md
validation.md
audit.md
repair.md
result.md
receipt.md
scores.json
state.json
```

`receipt.md` is mandatory and must include:

- original task
- mission id
- files changed
- commands run
- validation status
- audit status
- repair status
- final decision
- remaining risks

## 3. BuilderBrain + Research

For every serious task:

- Check BuilderBrain `/status`.
- Attempt context pack using existing `builderbrain_client.get_context`.
- Write status and context result to `research.md`.
- If task needs current facts, docs, or external tool knowledge, use Brave via existing key helpers.
- Never write keys to files.

## 4. Design Review Gate

Before OpenCode builds, create `design_review.md`.

V1 can use deterministic checks:

- `mission.md` exists and contains task.
- `acceptance.md` has checkboxes.
- forbidden actions are listed for risky tasks.
- expected files/outputs are explicit when inferable.

If checks fail, mark mission `blocked` and do not build.

Future/manual reviewers can use `06_REVIEWER_PROMPTS.md`.

Write structured output to `design_review.md`:

```text
# Design Review

Decision: PASS|FAIL|UNCERTAIN

Checks:
- mission_present: pass|fail
- acceptance_testable: pass|fail
- expected_outputs_explicit: pass|fail|not_applicable
- risky_actions_identified: pass|fail|not_applicable

Blocking Issues:
- ...
```

## 5. OpenCode Handoff

OpenCode execution prompt must point to files, not raw user prompt:

```text
Read mission.md and acceptance.md.
Complete exactly the mission.
Write execution notes to execution.md.
Do not claim tests passed unless you ran them.
```

Record the exact handoff prompt in `execution.md` or `receipt.md`.

## 6. Validation Gate

Add a validation step separate from audit.

For file-creation tasks, validation must inspect filesystem state directly.

Example:

```text
Create a file foo.txt with text Hello
```

Validation must check:

- `foo.txt` exists in the mission folder or specified target.
- content equals `Hello`.

For generic tasks, validation should at least record:

- expected artifacts
- commands run
- whether tests were run
- unknowns

Write this to `validation.md`.

Validation must be evidence-based. Prefer direct filesystem and subprocess checks over model opinions.

Write structured output:

```text
# Validation

Decision: PASS|FAIL|UNCERTAIN

Evidence:
- command: ...
- file_checked: ...
- expected: ...
- actual: ...

Failures:
- ...
```

Minimum deterministic validators:

- safe shell task validator: no mission folder created and director office used.
- file creation validator: expected path exists and exact content matches.
- mission package validator: required files exist and non-empty where required.
- service validator: local HTTP health endpoints respond when relevant.
- test validator: records exact command, exit code, and output preview.

## 7. Cross-Model Audit

Upgrade `audit_panel.py`.

V1 deterministic audit must check:

- validation passed
- execution output is non-empty
- no known meta-analysis phrases
- no command failure text
- acceptance criteria are addressed
- if code changed, tests or explicit reason are present

Provider audit:

- Use cheap GNOME-key providers when available.
- If providers fail, record failure and continue deterministic audit.
- Do not let provider failure crash the mission.
- Mark provider audit as `skipped` if not applicable or unavailable; do not pretend it ran.

Write structured output:

```text
# Audit

Decision: PASS|FAIL|UNCERTAIN

Deterministic Checks:
- validation_passed: pass|fail
- execution_non_empty: pass|fail
- no_meta_analysis: pass|fail
- no_command_failure: pass|fail
- acceptance_addressed: pass|fail|uncertain
- tests_evidenced_if_needed: pass|fail|not_applicable

Provider Reviews:
- provider: groq|nvidia|gemini
  status: pass|fail|uncertain|unavailable|skipped
  useful: true|false
  notes: ...

Blocking Issues:
- ...
```

## 8. Result Judge

Judge must return:

```text
PASS
FAIL
UNCERTAIN
```

PASS requires:

- design review passed
- validation passed
- audit passed
- no blocking risk

FAIL means concrete acceptance failure.

UNCERTAIN means incomplete evidence or provider/tool failure.

`result.md` must include:

```text
# Result

Final Judgment: PASS|FAIL|UNCERTAIN

Reasons:
- ...

Evidence Used:
- design_review.md
- validation.md
- audit.md
- scores.json

Next Action:
- none|repair|ask_boss|manual_review
```

## 9. Repair Once

If FAIL or UNCERTAIN:

- create `repair.md`
- run at most one OpenCode repair pass
- repair prompt must reference `mission.md`, `acceptance.md`, `validation.md`, and `audit.md`
- re-run validation and audit
- if still not PASS, stop and report blocked/uncertain

## 10. Scoring

`scores.json` must include:

```json
{
  "mission_id": "",
  "task_type": "",
  "executor": "opencode",
  "reviewers": [],
  "builderbrain_used": false,
  "brave_used": false,
  "design_review": "pass|fail|uncertain",
  "validation": "pass|fail|uncertain",
  "audit": "pass|fail|uncertain",
  "final_judgment": "pass|fail|uncertain",
  "retry_used": false,
  "issues_found": 0,
  "useful_reviewers": [],
  "future_hint": ""
}
```

Also append a JSONL record under:

```text
boss-system/lessons/provider_scores.jsonl
```

## 11. Implementation Shape

Prefer these functions or equivalent. Keep names if possible so future agents know where to look.

`mission_compiler.py`:

- `is_simple_task(task: str) -> bool`
- `create_mission(task: str) -> dict`
- `write_task_board_state(mission_path: Path, state: str, **fields) -> None`
- `build_handoff_prompt(mission_path: Path) -> str`

`research_panel.py`:

- `collect_research(task: str, mission_path: Path) -> dict`
- `needs_live_research(task: str) -> bool`

`design_review.py`:

- `run_design_review(mission_path: Path) -> dict`

`validation_gate.py`:

- `run_validation(mission_path: Path, task: str, result: str, office: str) -> dict`

`audit_panel.py`:

- `run_audit(mission_path: Path, execution_output: str, validation: dict | None = None) -> dict`

`result_judge.py`:

- `judge(mission_path: Path) -> str`

`provider_scores.py`:

- `write_scores(mission_path: Path, data: dict) -> None`
- `append_provider_score(data: dict) -> None`

`receipt_writer.py`:

- `write_receipt(mission_path: Path, final_state: dict) -> None`

`mission_board.py`:

- `create_board_item(mission_id: str, task: str) -> Path`
- `update_board_state(mission_id: str, state: str, **fields) -> None`
- `load_board_state(mission_id: str) -> dict`

`repair_runner.py`:

- `build_repair_prompt(mission_path: Path) -> str`
- `run_repair_once(mission_path: Path, original_task: str) -> dict`

## 12. Backward Compatibility

Existing callers of `director.run(...)` must still work.

Return state must still include:

- `result`
- `office`

Do not require the user to call a new API for basic behavior.
