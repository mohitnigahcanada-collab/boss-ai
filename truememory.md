# True Memory — Full Clone of Claude's Memory
**Last updated:** 2026-05-21 | **Source:** ~/.claude/projects/-home-mohit/memory/

---

## INDEX

| Memory | Type | Summary |
|--------|------|---------|
| [Permissions Setup](#permissions-setup) | feedback | bypassPermissions default, ask for rm/chmod/kill/curl |
| [Token Saving Workflow](#token-saving-workflow) | feedback | Haiku scans, Opus plans, Sonnet builds, handoff via files |
| [Role Split: Claude vs Opencode](#role-split) | feedback | Claude writes specs/MD, opencode does heavy lifting |
| [Boss System Kernel 2.0](#boss-system) | project | 18/18 COMPLETE, MCP Streamable HTTP, Gemini CLI fallback |
| [Remote Claude Project](#remote-claude) | project | Supervisor AI, WhatsApp UI, Tailscale, not yet built |

---

## Permissions Setup

**Type:** feedback | **File:** feedback_permissions_setup.md

User prefers `bypassPermissions` as the default mode (no prompts for normal dev tools), but explicitly requires confirmation (`ask`) for the 4 dangerous commands: `rm`, `chmod`, `kill`/`killall`, and `curl`.

**Why:** User wants a frictionless IDE experience but maintains a safety gate on destructive/exfiltration-risk commands.

**How to apply:** If settings.json is ever reset, restore: `defaultMode: bypassPermissions` + `ask` array for those 4 commands.

---

## Token Saving Workflow

**Type:** feedback | **File:** feedback_token_saving.md

User is highly cost-conscious. Repeatedly corrected the assistant for wasting tokens.

**The workflow:**
- **Scans / research / monitoring** → spawn Haiku sub-agent (Agent tool, model="haiku")
- **Planning / architecture** → Opus, kept tight
- **Building / mechanical execution** → Sonnet
- **Handoff between models** → via a FILE, not conversation context. Write a self-contained plan file → fresh session → read file and execute
- Heavy sub-agent results must return COMPACT bullet summaries, not raw dumps

**Why:** Long-running sessions re-process full context every turn. Fresh sessions + handoff files keep cost down across multi-session builds.

**How to apply:** For any multi-step task — delegate scans to Haiku, keep plans terse, write handoff files like `~/Desktop/director/BUILD_PLAN.md` so next session only needs that file.

---

## Role Split

**Type:** feedback | **File:** feedback_role_split.md

Claude's job = writing precise spec MD files and architecture plans. NOT executing long builds. Opencode/codex are the heavy lifters.

**Why:** User said "you are not the heavy lifter" — Claude burns context doing builds that opencode does better from a well-written spec.

**How to apply:** For any multi-file build, write a spec MD and hand to opencode. Do NOT generate Python files directly unless it's a tiny 1-file fix. Claude's value = spec quality.

---

## Boss System

**Type:** project | **File:** project_boss_system.md

### What it is
A local AI OS. Boss (user) gives natural language goals → Director routes to offices → offices execute → system learns and self-improves.

### Architecture
- **Boss** → boss.py CLI or boss_api.py HTTP :8001
- **Director** → LangGraph kernel (director.py)
- **Office 1 (codex)** → complex/risky coding
- **Office 2 (agy)** → research (BUG: meta-analysis, falls back)
- **Office 3 (opencode)** → quick tasks ← PRIMARY WORKING OFFICE
- **Office 4 (crew)** → CrewAI STUB (Python 3.14 incompatible)
- **BuilderBrain** → :8765, 27 books, running ✅
- **Dashboard** → :9000 dark UI (running via `boss-dashboard.service`)
- **Boss API** → :8001 (running via `boss-api.service`)

### Key Principles
- Python env: `~/langgraph-env/bin/python`
- API keys: GNOME Keyring (`secret-tool lookup service <name>`)
- All files at: `~/Desktop/director/`

### Build Status — 18/18 COMPLETE ✅
- final_test.py: 10/10 PASSING
- MCP Server: director_mcp_server.py — 12 tools, :8002
- MCP URL: `http://100.88.189.53:8002/mcp` (Streamable HTTP)

### MCP Server Status (✅ RUNNING)
- **Transport:** Switched from legacy SSE (/sse) to Streamable HTTP (/mcp)
- **/health works:** `curl http://localhost:8002/health` → `{"ok":true}`
- **Route/Mount status:** Fixed in code. `director_mcp_server.py` uses `Mount("/mcp", app=session_manager.handle_request)`.
- **Next test:** Verify a real MCP client can list and call tools through `http://100.88.189.53:8002/mcp`.

### Rate Limit Fallback (added 2026-05-21)
- `switch_ai.sh` — run when Claude hits rate limit
- **Gemini CLI:** v0.42.0 installed, boss-director MCP configured in `~/.gemini/settings.json`
- **MCP URL in Gemini:** `http://100.88.189.53:8002/mcp`
- **To use:** `gemini` in terminal → tools auto-loaded → type "call get_status tool"
- **ChatGPT Plus:** Available but read-only MCP (run_task won't work), needs HTTPS URL

### Services State
| Service | Status | Details |
|---------|--------|---------|
| BuilderBrain | ✅ Running | :8765, v2.0.0, 27 books |
| MCP Server | ✅ Running | :8002, /health OK, /mcp mounted with Streamable HTTP |
| LangGraph Studio | ✅ Running | smith.langchain.com/studio |
| GNOME Keyring | ✅ Loaded | Gemini, Groq, Brave, NVIDIA |
| Gemini CLI | ✅ Configured | v0.42.0, MCP wired up |
| Dashboard | ✅ Running | systemd user service `boss-dashboard.service`, :9000 |
| Boss API | ✅ Running | systemd user service `boss-api.service`, :8001 |
| LangFlow | ❌ Stub | Python 3.14 incompatible |
| CrewAI | ❌ Stub | Python 3.14 incompatible |

### Known Bugs (priority)
1. **agy meta-analysis** — Medium: interprets prompts as CLI flag questions; wrapper hardened in `office_spawner.py`
2. **opencode 0% success rate** — Low: will self-correct
3. **LangFlow stub** — Low
4. **CrewAI stub** — Low

### DO NOT TOUCH (from OpenCode handoff)
`director.py`, `model_router.py`, `office_spawner.py`, `boss.py`, `lesson_store.py`, `router_weights.py`

### Next Priority
1. Test MCP tool calls from the real remote client
2. Validate agy after the stricter execution wrapper
3. Install CrewAI with Python 3.13 venv

### To Continue in New Session
```bash
~/langgraph-env/bin/python ~/Desktop/director/healthcheck.py
curl http://localhost:8002/health
gemini  # test MCP tools
```

---

## Remote Claude

**Type:** project | **File:** project_remote_claude.md

User wants "Remote Claude" — a Supervisor AI that manages Claude Code remotely while user is away.

**Architecture:**
- WhatsApp-style browser UI at Tailscale IP 100.88.189.53:9000
- Supervisor AI (NVIDIA Nemotron / Groq) with user's goals as system prompt
- Claude Code running in a PTY, supervised by AI
- Three bubble types: user↔supervisor chat, Claude Code live activity feed

**Plan at:** `/home/mohit/Desktop/remote claude/PLAN.md`
**Status:** Planned, not yet built. Build time ~1.5–2 hours.
**Trigger:** When user says "build it" or "start remote claude"

---

## User Profile
- **Email:** mohitnigahcanada@gmail.com
- **Tailscale IP:** 100.88.189.53
- **API Keys:** GNOME Keyring (Gemini, Groq, Brave, NVIDIA), backup at ~/.nexus-secure/api-keys-backup.txt
- **ChatGPT:** Plus plan (read-only MCP)
- **Gemini CLI:** v0.42.0 installed and configured
