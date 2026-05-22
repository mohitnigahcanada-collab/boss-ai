# Industry-Grade Rulebook

This is the standard OpenCode must meet. Passing the old basic test is not enough.

## Core Standard

Build this like a production control plane for AI workers, not like a demo.

Every serious mission must have:

1. Durable state.
2. Explicit spec.
3. Evidence-based validation.
4. Independent audit.
5. Bounded repair.
6. Honest final judgment.
7. Learning record.
8. Human takeover path.

## Architecture Pattern

Use this pattern:

```text
Supervisor -> Context -> Research -> Spec -> Gate -> Builder -> Validator -> Auditor -> Judge -> Receipt -> Learning
```

Do not collapse these roles into one vague function.

## Required Gates

Each gate must write a file and a state transition.

| Gate | File | PASS requires |
|---|---|---|
| Context | `research.md` | BuilderBrain checked and result recorded |
| Research | `research.md` | Brave/provider research used when needed, or explicitly skipped |
| Spec | `mission.md`, `acceptance.md` | task and acceptance are testable |
| Design review | `design_review.md` | no blocking ambiguity |
| Build | `execution.md` | OpenCode handoff recorded and output captured |
| Validation | `validation.md` | direct evidence from filesystem/commands |
| Audit | `audit.md` | deterministic checks plus honest provider status |
| Judge | `result.md` | PASS/FAIL/UNCERTAIN with reasons |
| Receipt | `receipt.md` | final evidence package for Boss |
| Learning | `scores.json`, JSONL | useful routing/scoring data |

## Quality Bar By Task Type

### Shell/status task

- Must stay direct.
- Must not create mission folder.
- Must return `office=director`.

### File creation/edit task

- Must verify exact path.
- Must verify exact content when requested.
- Must list changed files.
- Must not pass only from OpenCode text output.

### Code edit task

- Must inspect git diff.
- Must run the most relevant available test/check.
- If no test exists, must state why and run at least syntax/import checks.
- Must record command, exit code, and output preview.

### Research task

- Must use BuilderBrain first.
- Must use Brave/current web only when freshness matters.
- Must cite source URLs in `research.md`.
- Must separate facts from model opinions.

### Risky task

- Must block for Boss approval before destructive/deploy/secret/process-kill/permission-changing actions.

## Prohibited Shortcuts

OpenCode must not:

- mark PASS from a single string search
- leave placeholder files
- skip validation because output "looks right"
- overwrite user changes casually
- modify unrelated files
- report tests passed without command output
- claim provider audit if provider was skipped or failed
- continue repairing after one failed repair pass
- hide uncertainty

## Evidence Requirements

Every final PASS must include evidence from at least two categories:

- filesystem check
- command output
- test result
- service health response
- structured reviewer/audit result
- explicit acceptance checklist status

For the `foo.txt` test, acceptable evidence is:

- mission folder path
- `foo.txt` exists
- `foo.txt` exact content is `Hello`
- validation decision PASS
- audit decision PASS
- result decision PASS
- receipt includes all of the above

## Human Takeover

Set state to `blocked` and stop when:

- validation fails after repair
- audit finds a major issue after repair
- required test cannot run and no substitute check is credible
- models disagree on safety
- task requires destructive or high-risk action
- BuilderBrain and research context are unavailable for a high-risk task

