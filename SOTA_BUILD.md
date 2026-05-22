# SOTA_BUILD.md — Boss System Upgrade Master Spec

> **For opencode:** When told "build sota-N", read this file first, then read
> `sota/N_*.md` for the full spec, then implement. Follow ALL rules below — no
> exceptions.

---

## HOW TO USE THIS FILE

| Command | What opencode does |
|---|---|
| `build sota-1` | Implement Graph State Persistence |
| `build sota-2` | Implement MCP Standard Integration |
| `build sota-3` | Implement HITL WebSocket Gates |
| `build sota-4` | Implement Multi-Agent Messaging |
| `build sota-5` | Implement Secure Sandbox VMs |
| `build sota-6` | Implement Telemetry & Observability |
| `build sota-7` | Implement Self-Healing Compile Loops |
| `build sota-all` | Implement all 7 in order 1→7 |

---

## STRICT RULES — MUST FOLLOW EVERY TIME

### R1 — Python Environment
- ALWAYS use `/home/mohit/langgraph-env/bin/python`
- NEVER use `python3` or `python` bare — they point to system Python 3.14 which has NO packages
- All new scripts MUST start with shebang: `#!/home/mohit/langgraph-env/bin/python`

### R2 — Working Directory
- ALL work happens inside `/home/mohit/Desktop/director/`
- New modules go directly in that folder unless spec says otherwise
- NEVER create files outside `~/Desktop/director/` without explicit instruction

### R3 — No Stubs, No Mocks, No TODOs
- Every class and function MUST be fully implemented
- No `pass`, no `raise NotImplementedError`, no `# TODO: implement later`
- If a dependency is missing, install it with `/home/mohit/langgraph-env/bin/pip install <pkg>`

### R4 — No Breaking Changes
- NEVER modify `director.py` graph wiring unless the spec explicitly requires it
- NEVER rename existing functions or classes
- New features plug IN to the existing system — they do not replace it
- If you must edit an existing file, make the smallest possible diff

### R5 — Wire Into director.py Correctly
- New nodes are added via `graph.add_node()` and `graph.add_edge()`
- New services are imported at the TOP of `director.py` inside a `try/except ImportError`
  so the system degrades gracefully if a module is missing
- Format:
  ```python
  try:
      from new_module import NewFeature
      _NEW_FEATURE_AVAILABLE = True
  except ImportError:
      _NEW_FEATURE_AVAILABLE = False
  ```

### R6 — Real Verification Required
- After implementing, run the verification commands listed in each spec
- Capture output and confirm ALL acceptance criteria pass
- Write results to `sota/sota-N_RESULT.md` with: PASS/FAIL per criterion + actual output

### R7 — Database Files
- SQLite databases go in `boss-system/db/`
- Create the directory if it does not exist
- Schema migrations run automatically on startup via `CREATE TABLE IF NOT EXISTS`

### R8 — Systemd Services
- Any long-running service (WebSocket server, telemetry collector, etc.) gets a
  systemd user service file at `~/.config/systemd/user/boss-<name>.service`
- Pattern:
  ```ini
  [Unit]
  Description=Boss System <Name>
  After=network-online.target

  [Service]
  Type=simple
  ExecStart=/home/mohit/langgraph-env/bin/python /home/mohit/Desktop/director/<script>.py
  WorkingDirectory=/home/mohit/Desktop/director
  Restart=always
  RestartSec=5
  StandardOutput=journal
  StandardError=journal

  [Install]
  WantedBy=default.target
  ```
- Run: `systemctl --user daemon-reload && systemctl --user enable --now boss-<name>.service`

### R9 — Secrets & API Keys
- NEVER hardcode API keys
- ALWAYS read from environment: `os.getenv("KEY_NAME")`
- Keys available: `GROQ_API_KEY`, `GEMINI_API_KEY`, `NVIDIA_API_KEY`,
  `MISTRAL_API_KEY`, `OPENROUTER_API_KEY`, `BRAVE_API_KEY`

### R10 — healthcheck.py Must Stay Green
- After every SOTA build, run:
  `/home/mohit/langgraph-env/bin/python /home/mohit/Desktop/director/healthcheck.py`
- Critical checks must remain 2/2 OK
- If healthcheck breaks, STOP and fix before continuing

---

## SOTA-1 — Graph State Persistence

**Spec file:** `sota/1_graph_state_persistence.md`

**Deliverables:**
- `state_checkpointer.py` — `SQLiteCheckpointer` implementing `BaseCheckpointer`
- `boss-system/db/checkpoints.db` — auto-created on first run
- Wire into `director.py`: pass checkpointer to `StateGraph` via `compile(checkpointer=...)`

**Key files to create:**
```
director/state_checkpointer.py
```

**Install if missing:**
```bash
/home/mohit/langgraph-env/bin/pip install aiosqlite
```

**Acceptance check commands:**
```bash
/home/mohit/langgraph-env/bin/python -c "
from state_checkpointer import SQLiteCheckpointer
c = SQLiteCheckpointer('boss-system/db/test.db')
cid = c.save('sess1', 'context', {'goal': 'test'})
state = c.get('sess1')
assert state['goal'] == 'test', 'FAIL: state mismatch'
print('PASS: checkpoint save/restore OK')
"
```

---

## SOTA-2 — MCP Standard Integration

**Spec file:** `sota/2_mcp_standard_integration.md`

**Deliverables:**
- Fix existing `director_mcp_server.py` — change `Route("/mcp", ...)` to `Mount("/mcp", app=...)`
- Verify `curl http://localhost:8002/mcp` returns valid JSON-RPC response
- Restart `boss-mcp.service` after fix

**Key edit:**
```python
# WRONG (current):
Route("/mcp", handle_mcp)
# CORRECT:
Mount("/mcp", app=mcp_app)
```

**Acceptance check commands:**
```bash
curl -s -X POST http://localhost:8002/mcp \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","method":"tools/list","id":1}' | python3 -m json.tool
```

---

## SOTA-3 — HITL WebSocket Gates

**Spec file:** `sota/3_interactive_hitl_gates.md`

**Deliverables:**
- `hitl_gate.py` — `HITLWebSocketGate` class, port 8766
- `hitl_ui.html` — simple browser approval UI (single file, no framework)
- Wire into `director.py`: when `risk_score >= 60`, call `hitl_gate.request_approval()` before execute
- Systemd service: `boss-hitl.service`

**Key files to create:**
```
director/hitl_gate.py
director/hitl_ui.html
~/.config/systemd/user/boss-hitl.service
```

**Install if missing:**
```bash
/home/mohit/langgraph-env/bin/pip install websockets
```

**Acceptance check commands:**
```bash
systemctl --user is-active boss-hitl.service
/home/mohit/langgraph-env/bin/python -c "
import asyncio, websockets, json
async def test():
    async with websockets.connect('ws://localhost:8766') as ws:
        print('PASS: WebSocket connection OK')
asyncio.run(test())
"
```

---

## SOTA-4 — Multi-Agent Messaging

**Spec file:** `sota/4_direct_multiagent_messaging.md`

**Deliverables:**
- `message_bus.py` — `MessageBus` + `AgentNode` classes
- `agent_team.py` — `ResearcherAgent`, `ProgrammerAgent`, `ReviewerAgent`
- Wire into `director.py`: when `office == "opencode"` and task complexity is high,
  spawn a 3-agent team via `agent_team.run_team(task)`

**Key files to create:**
```
director/message_bus.py
director/agent_team.py
```

**Acceptance check commands:**
```bash
/home/mohit/langgraph-env/bin/python -c "
import asyncio
from message_bus import MessageBus, AgentNode
async def test():
    bus = MessageBus()
    a = AgentNode('sender', bus)
    b = AgentNode('receiver', bus)
    await a.send('receiver', {'task': 'hello'})
    msg = await asyncio.wait_for(b.queue.get(), timeout=2)
    assert msg['task'] == 'hello'
    print('PASS: message routing OK')
asyncio.run(test())
"
```

---

## SOTA-5 — Secure Sandbox VMs

**Spec file:** `sota/5_secure_sandbox_vms.md`

**Deliverables:**
- `sandbox_executor.py` — `SandboxExecutor` class using Docker
- Wire into `office_spawner.py`: when `office == "codex"`, wrap execution in sandbox
- Workspace dir: `boss-system/sandbox/`

**Key files to create:**
```
director/sandbox_executor.py
```

**Pre-check:**
```bash
docker --version || echo "DOCKER NOT INSTALLED — install before building sota-5"
```

**Acceptance check commands:**
```bash
/home/mohit/langgraph-env/bin/python -c "
from pathlib import Path
from sandbox_executor import SandboxExecutor
s = SandboxExecutor(Path('boss-system/sandbox'))
result = s.run_code_isolated('print(\"hello from sandbox\")')
assert result['exit_code'] == 0
assert 'hello from sandbox' in result['stdout']
print('PASS: sandbox execution OK')
"
```

---

## SOTA-6 — Telemetry & Observability

**Spec file:** `sota/6_telemetry_observability.md`

**Deliverables:**
- `telemetry.py` — `SQLiteTracer` implementing `BaseTracer`
- `boss-system/db/telemetry.db` — auto-created
- Wire into `director.py`: wrap every node with `tracer.start_span()` / `tracer.end_span()`
- `telemetry_report.py` — CLI to print last N runs with cost summary

**Key files to create:**
```
director/telemetry.py
director/telemetry_report.py
```

**Acceptance check commands:**
```bash
/home/mohit/langgraph-env/bin/python -c "
from telemetry import SQLiteTracer
t = SQLiteTracer('boss-system/db/telemetry.db')
sid = t.start_span('test_node', 'trace_001')
t.record_llm_call(sid, 'gemini-1.5-flash', 100, 50, 167)
t.end_span(sid, 'OK')
history = t.get_trace('trace_001')
assert len(history) == 1
print('PASS: telemetry record/query OK')
"
```

---

## SOTA-7 — Self-Healing Compile Loops

**Spec file:** `sota/7_self_healing_compile_loops.md`

**Deliverables:**
- `self_healing.py` — `TracebackParser` + `SelfHealingExecutor` classes
- Wire into `director.py` `repair_node`: replace current single-attempt repair
  with `SelfHealingExecutor.run_with_healing(cmd, max_retries=3)`
- On all-retry failure: revert via `git checkout -- <file>`

**Key files to create:**
```
director/self_healing.py
```

**Acceptance check commands:**
```bash
/home/mohit/langgraph-env/bin/python -c "
from self_healing import TracebackParser
p = TracebackParser()
raw = 'File \"/workspace/app.py\", line 42, in get_status\nKeyError: \"api_key\"'
result = p.parse_error(raw, 1)
assert result['line_number'] == 42
assert result['error_type'] == 'KeyError'
print('PASS: traceback parsing OK')
"
```

---

## BUILD ORDER (recommended)

```
sota-1  →  sota-2  →  sota-6  →  sota-7  →  sota-3  →  sota-4  →  sota-5
(foundation) (comms) (visibility) (healing) (safety UI) (speed)  (isolation)
```

## FINAL VERIFICATION (run after all 7)

```bash
/home/mohit/langgraph-env/bin/python healthcheck.py
# Must show: Critical 2/2 OK

systemctl --user status boss-api boss-dashboard boss-mcp boss-watchdog boss-hitl
# Must show: all active (running)

/home/mohit/langgraph-env/bin/python telemetry_report.py --last 5
# Must show last 5 runs with cost data

/home/mohit/langgraph-env/bin/python boss.py "write hello world to /tmp/test.txt"
# Must complete with: sandbox isolated, HITL gate shown if risk>=60,
# telemetry recorded, healthcheck still green
```
