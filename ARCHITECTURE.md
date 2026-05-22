# BOSS SYSTEM — COMPLETE ARCHITECTURE PLAN
**Director: Claude Code (Sonnet/Opus)**
**Written:** 2026-05-21
**Status:** Planning complete. Build in progress.

---

## THE VISION

User (Boss) talks naturally → Director (Claude) understands → routes to the right Office → offices execute with their AI models → results reported back → system learns and improves forever.

User never touches code. User just gives instructions.

---

## THE TEAM

```
👑 USER (Boss)
   ↓ natural language in Claude Code chat
🎬 CLAUDE CODE (Director)
   - Reads BuilderBrain for context before every task
   - Routes work to correct Office
   - Approves risky things
   - Monitors via Haiku (saves Claude tokens)
   ↓
┌──────────────────────────────────────────────────────┐
│                  OFFICE LAYER                        │
│                                                      │
│  🏢 OFFICE 1      🏢 OFFICE 2      🏢 OFFICE 3       │
│  CODEX            ANTIGRAVITY      OPENCODE          │
│  cmd: codex exec  cmd: agy         cmd: opencode run │
│  model: GPT-5.5   model: Gemini    model: Groq/any   │
│  spawned via      spawned via      spawned via       │
│  WezTerm          WezTerm          WezTerm           │
│  use: complex     use: research    use: quick tasks  │
│       coding           analysis        lightweight   │
│  subagents: YES   subagents: YES   subagents: NO     │
│  own LangFlow ✓   own LangFlow ✓   own LangFlow ✓   │
│  own MCP ✓        own MCP ✓        own MCP ✓         │
└──────────────────────────────────────────────────────┘
   ↓
🌊 LANGFLOW (shared workflow engine)
   - Each office can trigger LangFlow flows via REST API
   - POST /v1/run/$FLOW_ID
   - Runs headless: langflow run --backend-only --port 7860
   - Offices can CREATE new flows programmatically
   - Base flows: research, build, deploy, review
   ↓
🧠 BUILDERBRAIN (memory + healing + learning)
   - Already running at http://localhost:8765
   - Repo: ~/LIBRARY-MCP
   - MCP tools: brain_context_pack, brain_propose, brain_save_lesson, brain_status
   - Risk scorer: Low/Medium/High/Critical (auto-ask user if High/Critical)
   - Saves lesson after EVERY task
   - Self-healing: reads past failures, adjusts approach
```

---

## MODEL ROUTING (Haiku decides before every task)

```
Haiku analyzes task type → picks best model:

TASK TYPE          → OFFICE    → MODEL
─────────────────────────────────────────
Complex coding     → Office 1  → GPT-5.5 (Codex)
Deep research      → Office 2  → Gemini 3.5 Pro (agy --think)
Architecture       → Office 2  → Claude Opus 4.7 (agy --model)
Quick tasks        → Office 3  → Groq llama-3.3-70b (fast+free)
Content/writing    → Office 2  → Gemini 2.5 Flash
Critical/risky     → Office 1  → GPT-5.5 (most reliable)
Simple shell cmds  → DIRECTOR  → No office (direct execution)

Fallback chain: Primary fails → try next office → if all fail → report to user
```

---

## UPDATE / MONITORING SYSTEM

```
Tier 1 — Chat (only 3 events):
  - Task started ✅
  - Needs approval ⚠️ (BuilderBrain risk = High/Critical)
  - Task done/failed

Tier 2 — BuilderBrain Dashboard (http://localhost:8765):
  - Every agent step logged in real time
  - Which office working, doing what
  - Token usage, timing

Tier 3 — Log files (~/Desktop/director/logs/):
  - Full transcript of everything
  - office1.log, office2.log, office3.log, director.log

Haiku monitors constantly, only pings Director when truly needed.
```

---

## TOKEN SAVING RULES

```
1. Claude (Director) only for: planning, approvals, user conversation
2. Haiku handles: monitoring, routing decisions, progress summaries
3. Offices handle: ALL actual execution (zero Claude tokens)
4. BuilderBrain stores context: new session = read BuilderBrain = instant catchup
5. Mission files: Director writes plan to file, offices execute without Director
6. /compact when chat gets long
7. agy uses Gemini (Google free tier) = zero cost
8. OpenCode uses Groq (free tier) = zero cost
9. LangFlow runs locally = zero cost
```

---

## DIRECTORY STRUCTURE

```
~/Desktop/director/           ← ALL boss system files live here
├── ARCHITECTURE.md           ← THIS FILE (source of truth)
├── director.py               ← Main LangGraph orchestration (TO BUILD)
├── model_router.py           ← Haiku task classifier (TO BUILD)
├── office_spawner.py         ← WezTerm/kitty office launcher (TO BUILD)
├── langflow_client.py        ← REST API wrapper for LangFlow (TO BUILD)
├── builderbrain_client.py    ← BuilderBrain MCP wrapper (TO BUILD)
├── secrets_helper.py         ← ✅ DONE - reads keys from GNOME Keyring
├── multi_agent.py            ← ✅ DONE - 3-agent team (Gemini + Brave)
├── simple_agent.py           ← ✅ DONE - basic research agent
├── langgraph.json            ← ✅ DONE - Studio config
├── boss-system/
│   ├── load-keys.sh          ← ✅ DONE - loads all API keys from keyring
│   ├── logs/
│   │   ├── office1.log
│   │   ├── office2.log
│   │   ├── office3.log
│   │   └── director.log
│   └── missions/
│       └── current.md        ← Active mission file (offices read this)
└── flows/                    ← LangFlow flow definitions (TO BUILD)
    ├── research_flow.json
    ├── build_flow.json
    └── deploy_flow.json
```

---

## WHAT IS ALREADY DONE ✅

- [x] secrets_helper.py — reads Gemini, Groq, Brave, NVIDIA from GNOME Keyring
- [x] load-keys.sh — auto-loads all keys at shell startup (added to ~/.zshrc)
- [x] systemd timer — refreshes keys every 6h (boss-auth-watchdog)
- [x] simple_agent.py — LangGraph agent with Gemini 2.5 Flash + Groq fallback
- [x] multi_agent.py — 3-agent team (Researcher+Brave, Writer, Editor)
- [x] langgraph.json — LangGraph Studio config
- [x] LangGraph Studio running at https://smith.langchain.com/studio/?baseUrl=http://127.0.0.1:2024
- [x] langgraph-env venv with: langgraph, langchain-google-genai, langchain-groq, langchain-anthropic
- [x] BuilderBrain running at http://localhost:8765
- [x] Desktop/director folder created

---

## WHAT NEEDS TO BE BUILT (in order)

### STEP 1: Install missing packages
```bash
source ~/langgraph-env/bin/activate
pip install langflow crewai langchain-openai
```

### STEP 2: Build model_router.py
Uses Haiku to classify tasks and return: {office, model, timeout, mode}
```python
# Task comes in as string
# Returns: {"office": "codex"|"agy"|"opencode"|"director", "model": "...", "flags": [...]}
# Uses: ChatAnthropic(model="claude-haiku-4-5-20251001") — cheap and fast
```

### STEP 3: Build office_spawner.py
Spawns offices in WezTerm windows, captures output to log files
```python
# spawn_office(office_name, task, model, flags) → process
# Uses: wezterm start --always-new-process -- bash -c "..."
# Logs to: ~/Desktop/director/boss-system/logs/office{n}.log
# Returns: log_file_path (Director reads this for results)
```

### STEP 4: Build builderbrain_client.py
Wraps BuilderBrain REST API
```python
# get_context(task) → context_pack (call before every task)
# save_lesson(task, result, what_worked, what_failed) → (call after every task)
# propose_task(task) → {approved: bool, risk: str, notes: str}
# BASE_URL = "http://localhost:8765"
```

### STEP 5: Build langflow_client.py
Wraps LangFlow REST API for triggering flows
```python
# run_flow(flow_id, inputs) → result
# BASE_URL = "http://localhost:7860"
# POST /api/v1/run/{flow_id}
```

### STEP 6: Build director.py (MAIN FILE)
The LangGraph orchestration graph — the brain of the whole system
```python
# State: {user_task, context, office, model, result, risk, approved, lesson}
# Nodes:
#   1. context_node — fetch BuilderBrain context
#   2. classify_node — Haiku picks office + model
#   3. risk_node — BuilderBrain risk score, ask user if High/Critical
#   4. execute_node — spawn office via WezTerm, wait for result
#   5. report_node — send result summary to user in chat
#   6. learn_node — save lesson to BuilderBrain
# Entry: user_task
# Exit: after learn_node
```

### STEP 7: Start LangFlow headless
```bash
source ~/langgraph-env/bin/activate
langflow run --backend-only --port 7860 &
# Then build base flows via LangFlow API or UI
```

### STEP 8: Wire Codex as MCP server (Office 1 MCP mode)
```bash
codex mcp-server  # starts Codex as MCP server
# Then add to Claude Code MCP config
```

### STEP 9: Build the Web UI (using the system itself!)
```
Mission: "Build a web UI for the boss system"
→ Director routes to Office 1 (Codex, complex coding task)
→ Codex builds React frontend
→ Office 2 does research on best UI patterns
→ Director reviews and approves
→ Deploy locally first, then to web on user permission
```

---

## HOW OFFICES ARE CALLED (for agy to understand)

```python
# Office 1 — Codex
cmd = f"wezterm start --always-new-process -- bash -c \"\
  codex exec --skip-git-repo-check --ephemeral \
  -c 'sandbox_permissions=[\\\"disk-full-read-access\\\",\\\"network-full-access\\\"]' \
  '{task}' 2>&1 | tee ~/Desktop/director/boss-system/logs/office1.log\""

# Office 2 — Antigravity (agy)
cmd = f"wezterm start --always-new-process -- bash -c \"\
  source ~/.config/boss-system/load-keys.sh && \
  agy --print --print-timeout 30m --dangerously-skip-permissions \
  '{task}' 2>&1 | tee ~/Desktop/director/boss-system/logs/office2.log\""

# Office 3 — OpenCode
cmd = f"wezterm start --always-new-process -- bash -c \"\
  source ~/.config/boss-system/load-keys.sh && \
  opencode run '{task}' 2>&1 | tee ~/Desktop/director/boss-system/logs/office3.log\""
```

---

## AGY INSTRUCTIONS (for building while Director is at limit)

Hey agy! Director (Claude) hit usage limit. You are now acting director.
Read this file fully. Your job:

1. Install packages first:
   ```bash
   source ~/langgraph-env/bin/activate
   pip install langflow crewai langchain-openai
   ```

2. Build files in this order (all go in ~/Desktop/director/):
   - model_router.py (Step 2 above)
   - office_spawner.py (Step 3 above)
   - builderbrain_client.py (Step 4 above)
   - langflow_client.py (Step 5 above)
   - director.py (Step 6 above)

3. Use the secrets_helper.py already in ~/Desktop/director/ for all API keys
4. Use Gemini 2.5 Flash as your LLM (GEMINI_API_KEY is in environment)
5. Log everything to ~/Desktop/director/boss-system/logs/agy-build.log
6. When done, write summary to ~/Desktop/director/AGY_BUILD_REPORT.md

---

## WHEN DIRECTOR COMES BACK (after limit reset)

Say: "Read the architecture plan and AGY_BUILD_REPORT if it exists"
Director will: read ARCHITECTURE.md + AGY_BUILD_REPORT.md → instant context
Then continue from wherever agy left off.

---

## KEYS AVAILABLE (from GNOME Keyring via secrets_helper.py)

- GEMINI_API_KEY — Gemini 2.5 Flash (primary LLM, free tier)
- GROQ_API_KEY — Groq Llama-3.3-70b (fast fallback, free)
- BRAVE_API_KEY — Brave Search (real web search)
- NVIDIA_API_KEY — NVIDIA NIM (reasoning models)

All loaded via: source ~/.config/boss-system/load-keys.sh

---

## FIRST REAL TASK FOR THE SYSTEM (after it's built)

"Rebuild BuilderBrain from prototype to production-grade system"
This proves the whole system works end-to-end.
