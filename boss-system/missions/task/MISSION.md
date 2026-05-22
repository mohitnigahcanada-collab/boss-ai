# Mission: Build Boss System Mission OS

You are OpenCode, the main builder. Do not treat this as a casual prompt. Read every file in this task folder first, then implement the system described here.

## Objective

Upgrade Boss System so serious work is driven by high-quality local Markdown mission packages, not raw prompts.

## Current Root

Project root:

```text
/home/mohit/Desktop/director
```

Use:

```text
~/langgraph-env/bin/python
```

## Core Operating Model

OpenCode does 60-70% of implementation work. Other models and tools do the thinking around OpenCode:

- BuilderBrain: first context source.
- Brave: fresh web research.
- Groq/NVIDIA/Gemini: cheap second-dimension reviewers.
- Codex/Claude: high-value planning and code review when available.
- Agy: research/architecture, not shell execution.
- CrewAI: future structured multi-agent crews.
- LangFlow: future visual workflow and MCP tool layer.

## Build Requirements

Create a Mission OS that:

1. Classifies tasks as simple or serious.
2. Runs simple safe shell/status tasks directly.
3. Creates a local mission folder for serious tasks.
4. Writes mission files before execution.
5. Sends OpenCode a file path, not the raw user prompt.
6. Captures execution notes.
7. Runs second-dimension audits.
8. Judges pass/fail/uncertain.
9. Allows one repair pass.
10. Logs learning scores.

## Must Preserve

- Existing CLI/API/MCP/dashboard behavior.
- Existing `final_test.py` pass status.
- Existing services and ports.
- User edits and dirty files.
- GNOME Keyring secrecy: never print or write API keys.

## Do Not

- Do not rewrite the whole system.
- Do not install packages unless Boss explicitly asks.
- Do not make Google Drive part of v1 execution.
- Do not route serious coding directly from raw prompt to OpenCode.
- Do not trust OpenCode output without audit for serious tasks.

