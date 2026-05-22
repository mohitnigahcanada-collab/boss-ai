# Locked Decisions

## Operating Model

- Local-first. No Google Drive in execution path.
- OpenCode is default builder for coding and file work.
- Director is manager/control plane.
- BuilderBrain is first context source for serious tasks.
- Brave API is used for current external research.
- GNOME Seahorse keys power Gemini/Groq/NVIDIA/Brave without writing secrets to disk.
- Codex/Claude/Gemini are high-value reviewers/spec writers, not default mechanical builders.
- Groq/NVIDIA/Gemini are cheap second-dimension auditors.
- Agy is research/architecture only, not shell execution.
- CrewAI and LangFlow are future orchestration layers, not v1 blockers.

## Required Workflow

Simple tasks:

```text
safe shell/status -> director direct -> result
```

Serious tasks:

```text
task board item
-> BuilderBrain context
-> Brave/current research if needed
-> mission folder
-> spec + acceptance
-> design review gate
-> isolated OpenCode build
-> validation gate
-> cross-model audit
-> one repair pass if needed
-> final judge
-> receipt
-> scores + lessons
```

## Hard Rules

- Writer cannot be the only reviewer.
- Major audit finding blocks DONE.
- Tests/checks must be evidence, not claims.
- If repair fails once, stop and report honestly.
- Dangerous actions require Boss approval.
- Never print or write API keys.
- Never hide uncertainty.
- No placeholder success. A file that only says `Result: PASS` is not an audit.
- No empty final artifacts. `result.md`, `validation.md`, `audit.md`, `receipt.md`, and `scores.json` must contain useful evidence.
- No string-only validation when filesystem or command evidence is available.
- No broad rewrite. Improve the current working path with narrow, testable modules.
- No infinite loops. One repair pass only in v1.

## Rejection Conditions

OpenCode must treat the implementation as failed if any of these are true:

- `audit_panel.py` only checks for the word `error`.
- `result_judge.py` simply trusts `audit.md` without checking design review, validation, and scores.
- `result.md` or `receipt.md` is empty after a serious mission.
- `scores.json` lacks final judgment, validation status, audit status, retry status, and future hint.
- `director.run('Create a file foo.txt with text Hello')` cannot prove file content from disk.
- `healthcheck.py` or `final_test.py` fails.
