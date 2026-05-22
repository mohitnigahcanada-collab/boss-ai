# Learning Schema

Each mission writes `scores.json` and appends a JSONL record to the learning store.

## scores.json

```json
{
  "mission_id": "20260521-203000-example",
  "task_type": "code_edit",
  "executor": "opencode",
  "reviewers": ["groq", "nvidia", "gemini"],
  "builderbrain_used": true,
  "brave_used": false,
  "verification": "pass",
  "retry_used": false,
  "fallback_used": false,
  "issues_found": 0,
  "useful_reviewers": [],
  "bad_reviewers": [],
  "future_hint": "opencode worked well with exact mission file and acceptance checklist"
}
```

## Scoring Meaning

`verification`:

- `pass`
- `fail`
- `uncertain`

Reviewer is useful if it:

- finds a real bug
- catches missing verification
- improves acceptance criteria
- prevents unsafe action
- gives a better future routing hint

Reviewer is bad if it:

- hallucinates files
- ignores the mission
- gives generic advice
- contradicts verified evidence

