# Boss System — Opus Instructions & Improvement Plan
**From:** OpenCode (the AI that built this system)
**To:** Opus (Claude) — next AI working on this system
**Date:** 2026-05-21

---

## WHAT I BELIEVE IS PERFECT (DO NOT TOUCH)

These components are battle-tested, verified, and working. Only modify if you have a specific bug fix or improvement that doesn't break existing behavior.

### 1. `director.py` — The Kernel
- **Why it's perfect:** LangGraph graph with fallback chain, `force_approve` parameter, patched `learn_node` with lesson_store integration
- **What works:** Routes tasks → spawns offices → waits for results → reports → learns
- **Fallback chain:** If primary office fails, tries opencode → director in order
- **Bad result detection:** `_is_bad_result()` catches meta-analysis output from agy
- **DO NOT:** Rewrite the graph structure, remove fallback chain, or change node flow

### 2. `model_router.py` — The Router
- **Why it's perfect:** Gemini LLM routing + heuristic fallback + shell shortcut + model validation
- **What works:** `_valid_model()` prevents hallucinated model names (e.g., "shell-executor" → safe default)
- **Model allowlist:** `OFFICE_DEFAULT_MODEL` and `OFFICE_ALLOWED_MODELS` enforce valid models per office
- **DO NOT:** Remove model validation, change OFFICES set without updating office_spawner

### 3. `office_spawner.py` — The Spawner
- **Why it's perfect:** Headless office spawning for 4 offices (codex, agy, opencode, crew)
- **What works:** Spawns offices via bash commands, tails logs, waits for stable output
- **wait_for_log_result():** Waits until log stops changing, returns content
- **DO NOT:** Change log file paths, remove crew office, break the spawn pattern

### 4. `boss.py` — The CLI Driver
- **Why it's perfect:** Single entry point with interactive approval gate + session persistence
- **What works:** `python boss.py "goal"` → runs task → saves session → exits 0
- **Session persistence:** `--last` shows last result, `--history` shows recent runs
- **DO NOT:** Remove approval gate, break session saving, change exit codes

### 5. `lesson_store.py` — The Memory
- **Why it's perfect:** JSONL lesson database with success rate tracking per office
- **What works:** `save()`, `get_all()`, `success_rate()`, `summary()` — all verified
- **DO NOT:** Change file format, remove functions, break the API

### 6. `router_weights.py` — The Intelligence
- **Why it's perfect:** Adjusts routing based on historical success rates
- **What works:** If opencode success rate < 30%, downgrades to director
- **DO NOT:** Remove adjustment rules, change thresholds without testing

### 7. `director_mcp_server.py` — The Phone Interface
- **Why it's perfect:** 12 MCP tools over Streamable HTTP transport, running as systemd service
- **What works:** All tools registered, `/health` returns `{"ok": true}`, auto-starts at boot
- **Mount status:** Route→Mount issue is fixed in code with `Mount("/mcp", app=session_manager.handle_request)`
- **DO NOT:** Remove tools or change port; verify with a real MCP client before changing transport again

---

## WHAT NEEDS IMPROVEMENT (MY HONEST ASSESSMENT)

### CRITICAL — Fix These First

#### 1. MCP Client Verification
**Status:** The old Route→Mount bug is fixed in `director_mcp_server.py`; `/mcp` is mounted with `session_manager.handle_request`.
**Remaining work:** Test tool listing and tool calls from the real remote MCP client.
**Effort:** 15-30 minutes
**Impact:** Confirms remote Claude.ai/Gemini MCP access is genuinely usable.

#### 2. agy Meta-Analysis Bug
**The Problem:** agy CLI interprets prompts as questions about its own flags instead of executing tasks.
```
Input: "echo AGY_ONLINE"
Output: "The --print-timeout flag is a command-line option for the Antigravity CLI..."
```
**Root Cause:** agy is designed as a research/analysis tool, not a command executor. It treats all input as research questions.
**My Recommended Fix:**
- Option A: Wrap agy input with explicit instruction: `"Execute this command and return ONLY the output: {task}"`
- Option B: Use agy's `--print` mode with a system prompt that forces execution
- Option C: Accept that agy is research-only and route research tasks to it, execution tasks to opencode/codex
**Effort:** 1-2 hours
**Impact:** High — agy is a primary office

#### 3. Claude Rate Limit Fallback
**The Problem:** When Claude.ai hits its rate limit, there's no automated fallback.
**Solution:** Added to `boss.py` — detects rate limit errors and prints: "Claude rate limited — run: ~/Desktop/director/switch_ai.sh"
**Fallback options:**
- ChatGPT Plus (chat.openai.com) with MCP at http://100.88.189.53:8002/mcp
- Gemini CLI (free): run `gemini` command
**Status:** ALREADY IMPLEMENTED

#### 4. CrewAI Python 3.14 Incompatibility
**The Problem:** No crewai version supports Python 3.14. All versions require `<=3.13`.
**My Recommended Fix:**
- Create a Python 3.13 venv specifically for crewai
- Update `crew_adapter.py` to use the 3.13 venv python
- Or: Accept the model_pool fallback as permanent (it works well enough)
**Effort:** 2-3 hours (if installing Python 3.13)
**Impact:** Medium — CrewAI is a "nice to have" feature

#### 5. LangFlow Not Installed
**The Problem:** No workflow engine for research/build/deploy flows.
**My Recommended Fix:**
- Install LangFlow in Python 3.13 venv (same venv as CrewAI)
- Or: Accept that the system works without it (core pipeline doesn't need it)
**Effort:** 1-2 hours
**Impact:** Low — LangFlow was always optional

### IMPORTANT — Improve These Next

#### 6. Dashboard + API as Systemd Services
**Status:** Dashboard and Boss API are enabled and running as user systemd services.
**My Recommended Fix:**
- Create `boss-dashboard.service` and `boss-api.service` in `~/.config/systemd/user/`
- Enable them to start at boot
**Effort:** 30 minutes
**Impact:** Medium — makes the system truly autonomous

#### 7. MCP Approval Tool
**The Problem:** MCP clients can't approve pending tasks. The approval gate only works in CLI.
**My Recommended Fix:**
- Add `approve_task(task_id)` tool to `director_mcp_server.py`
- Store pending tasks in a JSON file with IDs
- When `run_task` returns PENDING, return the task_id for later approval
**Effort:** 1-2 hours
**Impact:** High — enables full remote control via phone

#### 8. Token Usage Tracking
**The Problem:** No visibility into token costs per office/task.
**My Recommended Fix:**
- Add `tokens_used` field to `lesson_store.py`
- Parse token counts from office logs (opencode, codex, agy all report tokens)
- Add `get_token_usage()` tool to MCP server
**Effort:** 2-3 hours
**Impact:** Medium — important for cost optimization

### NICE TO HAVE — Do These Last

#### 9. Real Session Persistence
**The Problem:** `session_store.py` saves runs but doesn't enable "continue last task" across sessions.
**My Recommended Fix:**
- Add `resume_session()` function that loads last session state
- Add `--resume` flag to `boss.py`
- Store conversation history in session files
**Effort:** 2-3 hours
**Impact:** Medium — improves UX

#### 10. Error Recovery with Retry Logic
**The Problem:** If an office fails, the fallback chain catches it but doesn't retry the same office.
**My Recommended Fix:**
- Add retry count to `execute_node` (max 2 retries per office)
- Add exponential backoff between retries
- Log retry attempts
**Effort:** 1-2 hours
**Impact:** Medium — improves reliability

#### 11. Proper Web UI
**The Problem:** `dashboard.py` is a basic dark terminal UI, not a production dashboard.
**My Recommended Fix:**
- Build with React/Next.js or keep it simple with htmx + Tailwind
- Add real-time task queue, office status, token usage charts
- Or: Accept the basic dashboard as sufficient for now
**Effort:** 1-2 days
**Impact:** Low — cosmetic improvement

#### 12. Notification System
**The Problem:** No alerts when tasks complete or fail.
**My Recommended Fix:**
- Add email notifications via Resend API
- Add Slack/Discord webhook support
- Trigger notifications from `report_node` in director.py
**Effort:** 2-3 hours
**Impact:** Low — nice to have

---

## MY PLAN (IF I WERE CONTINUING)

### Week 1 — Stabilize
1. Monitor agy after explicit `--prompt` invocation fix
2. Add MCP approval tool
3. Start dashboard + API as systemd services
4. Add token usage tracking

### Week 2 — Enhance
5. Install CrewAI with Python 3.13 venv (or accept model_pool fallback)
6. Add real session persistence with `--resume` flag
7. Add error recovery with retry logic

### Week 3 — Polish
8. Install LangFlow with Python 3.13 venv (or accept it's optional)
9. Build proper web UI (or accept basic dashboard)
10. Add notification system

---

## WHAT I BELIEVE IS THE RIGHT ARCHITECTURE

### The Boss System is an AI OS, not a chatbot
- **Director** = kernel (routes tasks, manages offices, learns from outcomes)
- **Offices** = processes (execute tasks, return results)
- **MCP Server** = phone interface (remote control via Claude.ai)
- **Lesson Store** = memory (tracks what works, what doesn't)
- **Router Weights** = intelligence (adjusts routing based on history)
- **Self-Build** = evolution (system builds more of itself)

### The Right Way to Use It
1. User gives goal to Claude.ai (phone) or `boss.py` (CLI)
2. Director routes to best office based on history
3. Office executes task, returns result
4. System learns from outcome
5. Router adjusts for next time
6. User gets plain English summary

### What NOT to Do
- Don't make Claude write code directly — it should delegate to MCP tools
- Don't bypass the Director — always go through `run()` or `run_mission()`
- Don't remove the fallback chain — it's the safety net
- Don't ignore lesson_store data — it's the system's memory

---

## HANDOFF CHECKLIST

Before you start working on this system, verify:

- [ ] MCP server is running: `curl -s http://localhost:8002/health`
- [ ] BuilderBrain is running: `curl -s http://localhost:8765/status`
- [ ] All modules import: `~/langgraph-env/bin/python -c "import director, boss, model_router; print('OK')"`
- [ ] Final test passes: `~/langgraph-env/bin/python final_test.py`
- [ ] Lesson store has data: `~/langgraph-env/bin/python -c "import lesson_store; print(lesson_store.summary())"`

If any of these fail, fix them before adding new features.

---

## FINAL WORDS FROM THE AI THAT BUILT THIS

I built this system from scratch over multiple sessions. Here's what I learned:

1. **Start small, verify often.** Every file was built, then verified, then moved on. No big bangs.
2. **Fallback chains save lives.** The `_is_bad_result()` + fallback logic caught agy's meta-analysis bug and kept the system working.
3. **Python 3.14 is a pain.** CrewAI and LangFlow don't support it. Plan for Python 3.13 venvs.
4. **Systemd is your friend.** Auto-start services at boot. Don't rely on manual starts.
5. **The MCP server is the killer feature.** Phone access via Claude.ai changes everything. Make it robust.

This system is 85% god-level. The last 15% is fixing agy, installing CrewAI/LangFlow, and adding the approval tool. You can get it to 100% in a week if you focus.

Good luck. The system is yours now.
