# Boss System Mission OS Task Package

This folder is the source of truth for the OpenCode build mission.

Goal: make Boss System smart by changing the operating model from raw prompts to local Markdown mission files.

OpenCode is the heavy builder. Codex, Claude, Gemini, Groq, NVIDIA, Brave, BuilderBrain, CrewAI, and LangFlow are planning, research, review, orchestration, and learning layers around it.

## What Happens When Boss Says Go

1. OpenCode reads `OPEN_CODE_EXECUTION_PROMPT.md`.
2. OpenCode follows `MISSION.md` and `IMPLEMENTATION_SPEC.md`.
3. It builds a local Mission OS inside `/home/mohit/Desktop/director`.
4. Serious tasks create mission folders with `mission.md`, `acceptance.md`, `plan.md`, `research.md`, `execution.md`, `audit.md`, `result.md`, and `scores.json`.
5. Simple commands still run directly.
6. BuilderBrain is checked first for context.
7. Brave and GNOME-key model providers support research and second-dimension audits.
8. OpenCode executes; other models audit; Director judges and logs who was useful.

## Files

- `MISSION.md` - main OpenCode mission.
- `IMPLEMENTATION_SPEC.md` - exact system behavior to build.
- `OPEN_CODE_EXECUTION_PROMPT.md` - prompt to paste into OpenCode.
- `OPERATOR_GUIDE.md` - how the whole AI team should be used.
- `RESEARCH_STACK.md` - BuilderBrain, Brave, and Seahorse model usage.
- `CREWAI_LANGFLOW_STRATEGY.md` - how to use CrewAI and LangFlow at high leverage.
- `REVIEWER_PROMPTS.md` - prompts for Codex, Claude, Gemini, Groq, NVIDIA.
- `ACCEPTANCE.md` - done criteria.
- `TEST_PLAN.md` - verification commands and scenarios.
- `LEARNING_SCHEMA.md` - scoring data model.
- `ROADMAP.md` - staged rollout.

