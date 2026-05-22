# OpenCode Execution Prompt

Paste this into OpenCode from `/home/mohit/Desktop/director`:

```text
You are the heavy builder for Boss System. Do not improvise from this prompt alone.

First read this task package:
/home/mohit/Desktop/director/boss-system/missions/task/README.md
/home/mohit/Desktop/director/boss-system/missions/task/MISSION.md
/home/mohit/Desktop/director/boss-system/missions/task/IMPLEMENTATION_SPEC.md
/home/mohit/Desktop/director/boss-system/missions/task/OPERATOR_GUIDE.md
/home/mohit/Desktop/director/boss-system/missions/task/RESEARCH_STACK.md
/home/mohit/Desktop/director/boss-system/missions/task/CREWAI_LANGFLOW_STRATEGY.md
/home/mohit/Desktop/director/boss-system/missions/task/ACCEPTANCE.md
/home/mohit/Desktop/director/boss-system/missions/task/TEST_PLAN.md
/home/mohit/Desktop/director/boss-system/missions/task/LEARNING_SCHEMA.md

Then implement the Mission OS exactly.

Rules:
- Use /home/mohit/Desktop/director as the project root.
- Use ~/langgraph-env/bin/python for Python checks.
- Keep changes surgical.
- Do not install packages.
- Do not write API keys to disk.
- Do not make Google Drive part of v1.
- Preserve existing CLI/API/MCP/dashboard behavior.
- Run the tests in TEST_PLAN.md before reporting done.

When complete, write a concise summary of changed files, verification output, and any remaining risks.
```

Optional CLI form:

```bash
opencode run --print-logs --pure "Read and execute /home/mohit/Desktop/director/boss-system/missions/task/OPEN_CODE_EXECUTION_PROMPT.md"
```

