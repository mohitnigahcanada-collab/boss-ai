# Reviewer Prompts

## Design Review Prompt

```text
Review this mission package before implementation.

Check:
- Is the task clear?
- Are expected files/outputs explicit?
- Are acceptance criteria testable?
- Are risky actions identified?
- Is OpenCode told exactly where to write results?
- Is anything ambiguous enough to block implementation?

Return:
- PASS or FAIL
- blocking issues
- exact edits needed in mission.md or acceptance.md
```

## Code Review Prompt

```text
Review implementation against mission.md, acceptance.md, validation.md, audit.md, and receipt.md.

Find:
- bugs
- missing validation
- fake test claims
- unsafe changes
- files changed outside scope
- weak scoring/learning

Return findings first, then PASS/FAIL/UNCERTAIN.
```

## Provider Audit Prompt

```text
You are an independent reviewer. The builder was OpenCode.

Inputs:
- original task
- mission.md
- acceptance.md
- execution.md
- validation.md

Decide:
- Did it actually complete the task?
- What evidence proves it?
- What is missing?
- Should the system repair, stop, or pass?

Return compact JSON:
{
  "decision": "PASS|FAIL|UNCERTAIN",
  "issues": [],
  "useful": true,
  "future_hint": ""
}
```

## Final Judge Prompt

```text
Act as the final judge. Do not trust executor claims.

Use only evidence from:
- filesystem checks
- command output
- validation.md
- audit.md
- scores.json
- receipt.md

Return:
- final decision
- evidence
- remaining risk
- whether Boss should trust the result
```

