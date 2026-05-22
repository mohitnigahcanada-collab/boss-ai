# Failures To Avoid

This file exists because the previous OpenCode pass produced a working but shallow system.

## Previous Failure Pattern

Bad pattern:

```python
if "error" in execution_output.lower():
    FAIL
else:
    PASS
```

Why bad:

- silent wrong work passes
- empty result can pass
- missing files can pass
- fake executor claims pass

## Required Replacement

Use evidence:

- exact file existence
- exact file content
- command exit code
- required artifact completeness
- acceptance criteria status
- reviewer/provider status

## Bad Pattern: Empty Result

Bad:

```text
# Result
```

Required:

```text
# Result

Final Judgment: PASS

Reasons:
- foo.txt exists
- foo.txt content exactly equals Hello
- validation passed
- audit passed

Next Action:
- none
```

## Bad Pattern: Vague Scores

Bad:

```json
{"verification":"pass"}
```

Required:

```json
{
  "design_review": "pass",
  "validation": "pass",
  "audit": "pass",
  "final_judgment": "pass",
  "retry_used": false,
  "future_hint": "file creation tasks validate by exact filesystem content"
}
```

## Bad Pattern: Pretend Providers Ran

If Groq/NVIDIA/Gemini are not called, mark:

```json
{"provider_audit": "skipped"}
```

Do not claim cross-model review happened unless the system actually called a provider or a manual prompt result was supplied.

