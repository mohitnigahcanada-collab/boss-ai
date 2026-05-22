# CrewAI and LangFlow Strategy

## CrewAI

CrewAI should become the structured team brain, not the main coder.

Use CrewAI for:

- Researcher crew
- Architect crew
- Reviewer crew
- Judge crew
- learning and memory across runs

Target future flow:

```text
Researcher -> Architect -> OpenCode Builder -> Reviewer -> Judge -> Memory
```

Use CrewAI features when available:

- crews with clear roles
- sequential and hierarchical processes
- planning enabled
- memory and knowledge sources
- human feedback gates
- flow state

Current constraint:

CrewAI is stubbed because of Python 3.14 incompatibility. V1 must work without it. Do not block Mission OS on CrewAI.

## LangFlow

LangFlow should become the visual workflow and MCP exposure layer.

Use LangFlow for:

- reusable research flows
- reusable audit flows
- visual debugging of orchestration
- exposing flows as MCP tools
- connecting to Director MCP

Target future flows:

- `research_context_flow`
- `mission_spec_review_flow`
- `execution_audit_flow`
- `provider_score_summary_flow`

Current constraint:

LangFlow is stubbed/not running. V1 must work without it. Build interfaces so LangFlow can be plugged in later.

## Principle

CrewAI and LangFlow are orchestration accelerators. OpenCode remains the builder. Director remains the control plane.

