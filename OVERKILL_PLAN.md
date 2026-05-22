# Boss System — Overkill God Level Plan

## The Vision

```
You (phone, anywhere, anytime)
    ↓ natural language — vague is fine
Claude.ai  ← THE BOSS AI
    • understands your intent
    • scans codebase for context
    • plans intelligently (smarter than planner.py)
    • calls MCP tools in sequence
    • summarizes results back to you in plain English
    • remembers conversation context
    ↓ MCP tools (Tailscale: 100.88.189.53:8002)
Director MCP Server  ← THE BRIDGE
    ↓
Director (LangGraph)  ← THE ROUTER
    • classifies task type
    • picks best office
    • learns from outcomes
    • fallback chain if office fails
    ↓
Offices  ← THE WORKERS
    ├── opencode     (quick edits, free tokens)
    ├── agy/Gemini   (research, architecture)
    ├── CrewAI       (multi-agent planning)
    └── Claude Code  (nuclear option — full agent)
    ↓
Self-Improvement Loop  ← GETS SMARTER EVERY TASK
    • lesson_store records outcomes
    • router_weights improves routing
    • self_upgrade generates new tools
```

## Why Claude.ai as the Boss is God-Level

Claude.ai is already a frontier AI. When you give it MCP tools:
- It understands vague goals better than any router
- It plans steps better than planner.py (Groq model)
- It reads results and gives you a human summary
- It asks clarifying questions naturally
- It remembers the full conversation context
- It decides run_task vs run_mission vs scan_project automatically

You stop managing the system. Claude manages the system. You manage Claude.

## The Role Split (Strict)

| Layer | Who | Does what |
|---|---|---|
| **Boss** | You | Vague goal in plain English |
| **Boss AI** | Claude.ai | Understands, plans, orchestrates, reports |
| **Bridge** | MCP Server | Exposes Director tools to Claude |
| **Router** | Director | Classifies, routes, learns |
| **Workers** | Offices | Execute the actual work |

Claude NEVER writes code directly.
Claude ALWAYS uses MCP tools to delegate to Director.
Director ALWAYS routes to the right office.
Offices ALWAYS do the actual work.

## What's Built / What's Next

### Phase 1 — DONE ✅
- Director kernel (15/15 steps)
- MCP Server spec written (step 16)

### Phase 2 — MCP Tools Expansion (step 17)
More tools = Claude has full situational awareness:
- `scan_project(path)` → Claude sees your codebase before planning
- `read_file(path)` → Claude reads specific files on demand
- `save_goal(goal, priority)` → persistent goal queue
- `get_pending_goals()` → what's queued, resume anytime
- `get_mission_history(n)` → what ran, what succeeded
- `run_healthcheck()` → system health in one call
- `trigger_self_upgrade()` → system builds itself on command

### Phase 3 — Claude Boss System Prompt (step 18)
The prompt you paste into Claude.ai Project Instructions.
Makes Claude perfectly calibrated as the Boss AI:
- Knows its tools and when to use each
- Knows the office hierarchy
- Asks the right clarifying questions
- Never heavy lifts — always delegates
- Reports in your style

### Phase 4 — Claude Code as Office 5 (step 19) [future]
The nuclear option office. For tasks that need:
- Web browsing
- Multi-file refactors
- Sub-agent spawning
- Full Claude model power

## The Overkill Scenarios (Once Fully Built)

### Scenario 1: Morning Briefing
```
You: "what happened overnight?"
Claude: calls get_mission_history(10)
Claude: "3 tasks completed: fixed the API bug, added 47 tests,
         updated dashboard. 1 task failed (agy timeout, retried via opencode).
         Router now prefers opencode for your codebase type."
```

### Scenario 2: Vague Goal → Smart Execution
```
You: "make the app better"
Claude: calls scan_project("~/myproject")
Claude: sees slow queries, missing tests, hardcoded secrets
Claude: "I found 3 issues. Running them now..."
Claude: calls run_task("add DB indexes to users table")
Claude: calls run_task("write test suite for auth module")
Claude: calls run_task("move secrets to .env file")
Claude: "Done. 3 improvements made. Want me to commit?"
```

### Scenario 3: Long-Term Goal
```
You: "make the app production-ready, not urgent"
Claude: calls save_goal("production-ready checklist", priority=2)
Claude: "Saved. I'll work on it across sessions."
--- next day ---
You: "continue"
Claude: calls get_pending_goals()
Claude: picks up exactly where it left off
```

### Scenario 4: System Levels Up
```
You: "upgrade yourself"
Claude: calls trigger_self_upgrade()
Director: runs TASKS_PHASE2 + generates TASKS_PHASE3 + builds them
Claude: "System upgraded. 4 new modules built. Routing improved by 12%."
```

### Scenario 5: Emergency
```
You: "API is broken, fix it now"
Claude: calls scan_project() + read_file("server.py")
Claude: sees the bug
Claude: calls run_mission("debug and fix broken API endpoint")
Claude: "Fixed. The issue was a missing null check on line 47. Committed."
```

## The Specs (for Opencode)

| Spec | Builds | Est. time |
|---|---|---|
| 16-director-mcp-server.md | director_mcp_server.py | WRITTEN ✅ |
| 17-mcp-tools-phase2.md | 7 new MCP tools added to server | WRITTEN ✅ |
| 18-claude-boss-prompt.md | Claude.ai system prompt | WRITTEN ✅ |

## Total State After All 3 Built

You open Claude.ai on your phone.
You say one sentence.
Everything else happens automatically.
You get a summary when it's done.
The system is smarter than yesterday.

That is the overkill god-level.
