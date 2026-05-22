# Operator Guide

## Roles

OpenCode is the builder. It gets precise `.md` files and does file edits, tests, and repeated implementation.

Codex is the senior code reviewer and risky-code backup. Use it for deep review, API design, and high-risk changes.

Claude is the spec writer and judgment layer. Use it to improve mission files, acceptance criteria, and final reports.

Gemini/Agy is the broad research and architecture layer. Use it for external reasoning, comparison, and high-context planning.

Groq is the fast critic. Use it for cheap sanity checks.

NVIDIA models are alternate critics and fallback reviewers.

Brave is live web search. Use it for current facts and source discovery.

BuilderBrain is local memory and repo context. Use it before every serious task.

CrewAI is the future structured crew engine. Use it for repeatable role-based crews once Python compatibility is fixed.

LangFlow is the future visual workflow/MCP tool layer. Use it to expose reusable research and audit flows.

## Work Modes

### Simple

Direct execution:

- shell/status checks
- current health
- file reads
- quick questions

### Serious

Mission package required:

- coding
- debugging
- architecture
- research
- system services
- MCP/API changes
- anything risky

### High Risk

Plan and approval required:

- destructive commands
- secrets
- deployment
- auth
- payments
- process killing
- permission changes

## Main Principle

Do not ask OpenCode to think from a messy user prompt. Give OpenCode a sharp mission file.

