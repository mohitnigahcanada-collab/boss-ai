# Reviewer Prompts

Use these prompts manually or through future automation.

## Claude / Spec Reviewer

```text
Review this mission package for clarity, missing acceptance criteria, risk, and ambiguity.

Files:
- mission.md
- acceptance.md
- plan.md

Return:
1. Blocking issues
2. Missing context
3. Better acceptance criteria
4. Safer OpenCode instructions
5. Final PASS/REVISE decision
```

## Codex / Code Reviewer

```text
Review the implementation against the mission and acceptance criteria.

Focus on:
- bugs
- regressions
- unsafe edits
- missing tests
- bad abstractions
- broken existing behavior

Return findings first with file/line references when possible.
```

## Gemini / Research + Architecture Reviewer

```text
Review this plan from architecture and systems perspective.

Check:
- role separation
- workflow reliability
- missing research
- better use of available tools
- long-term maintainability

Return concise recommendations and PASS/REVISE.
```

## Groq / Fast Critic

```text
Act as a fast critical reviewer.

Find:
- obvious mistakes
- claims without evidence
- missing verification
- confusing instructions

Return only the top issues and PASS/FAIL/UNCERTAIN.
```

## NVIDIA / Alternate Technical Reviewer

```text
Review the output as an independent technical reviewer.

Focus on:
- implementation feasibility
- edge cases
- operational reliability
- scoring and logging gaps

Return concise critique and final decision.
```

