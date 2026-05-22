# Operating Model

## Vision

Boss gives natural-language instructions. Director understands the task, reads memory, checks risk, selects the right office or service, monitors execution, reports results, and saves lessons.

Boss should not need to manage code, terminals, virtual environments, API keys, or command syntax.

## Roles

### Boss

Boss defines intent.

Examples:

- "Build a web UI for this system."
- "Research the best way to deploy this."
- "Fix the failing tests."
- "Rebuild BuilderBrain from prototype to production grade."

Boss approves high-risk actions.

### Director Kernel

The Director is the nervous system.

It should:

- Read the current mission.
- Ask BuilderBrain for context.
- Classify task type.
- Score risk.
- Select office or capability.
- Write mission packets.
- Spawn offices.
- Read logs.
- Summarize results.
- Save lessons.
- Fall back when tools fail.

It should not:

- Import LangFlow directly.
- Import CrewAI directly.
- Import Torch/CUDA.
- Own heavy workflow dependencies.
- Become a fragile all-in-one Python app.

### BuilderBrain

BuilderBrain is memory, learning, and self-healing.

It stores:

- Project context.
- Past failures.
- Successful patterns.
- Risk scoring.
- Lessons after every task.

Before each task, Director asks BuilderBrain for context. After each task, Director saves what worked and what failed.

### Offices

Offices are external executors.

Office 1: Codex

- Complex coding.
- Risky implementation.
- Refactors.
- Tests.
- Production-grade patches.

Office 2: Antigravity / agy / Gemini

- Research.
- Planning.
- Architecture.
- Content and analysis.
- High-level synthesis.

Office 3: OpenCode / Groq

- Quick tasks.
- Lightweight edits.
- Fast checks.
- Simple shell or code operations.

Offices read mission packets and write logs/results. They should not need Director to micromanage every step.

### LangFlow

LangFlow is a workflow service, not the Director.

It runs separately and exposes HTTP flows:

- Research flow.
- Build flow.
- Review flow.
- Deploy flow.

Director and offices call LangFlow by REST API. If LangFlow is down, Director routes around it.

### CrewAI

CrewAI is an optional team capability.

Use it when one office needs multiple internal roles, for example:

- Researcher.
- Planner.
- Builder.
- Reviewer.

CrewAI is not required for the first Director loop. It should be isolated until it proves useful.

## Non-Negotiable Principle

No single dependency should be able to break the whole Boss System.

