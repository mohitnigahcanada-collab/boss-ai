# ANTIGRAVITY_MCP_TEST.md — Connect Boss MCP to Antigravity + Full Test

> **For opencode:** Read this entire file before touching anything.
> Execute every section IN ORDER. Do not stop between sections.
> Python: ALWAYS `/home/mohit/langgraph-env/bin/python`
> Working dir: `/home/mohit/Desktop/director/`
> Write results into `ANTIGRAVITY_TEST_DONE.md` at the end.

---

## CONTEXT

The Boss System has two MCP servers:
- `director_mcp_server.py` — HTTP/SSE on port :8002 (for web clients)
- `mcp_server_stdio.py` — JSON-RPC stdio (for CLI clients like agy)

The Antigravity IDE has its MCP config at:
`~/.config/Antigravity/User/mcp.json`

It already has: sequential-thinking, github, brave-search, memory, builderbrain.

**Goal:** Add Boss as an MCP server inside Antigravity IDE so Antigravity can call Boss directly. Then test the full updated Boss AI pipeline.

---

## SECTION 1 — Start and verify boss-mcp.service

**Step 1:** Check if boss-mcp service is running:
```bash
systemctl --user status boss-mcp.service
```

**Step 2:** If not running, start it:
```bash
systemctl --user start boss-mcp.service
```

**Step 3:** Verify HTTP endpoint responds:
```bash
curl -s http://localhost:8002/health
```
Expected: `{"ok":true}`

**Step 4:** If curl fails, start the server directly in background and test:
```bash
/home/mohit/langgraph-env/bin/python /home/mohit/Desktop/director/director_mcp_server.py &
sleep 3
curl -s http://localhost:8002/health
```

Record actual output in ANTIGRAVITY_TEST_DONE.md.

---

## SECTION 2 — Add Boss MCP to Antigravity IDE config

**Read** the current file:
```
~/.config/Antigravity/User/mcp.json
```

**Add** this entry inside the `"mcpServers"` object (alongside existing entries):

```json
"boss-director": {
  "command": "/home/mohit/langgraph-env/bin/python",
  "args": [
    "/home/mohit/Desktop/director/mcp_server_stdio.py"
  ],
  "type": "stdio"
}
```

**Also add** the HTTP version as a backup:
```json
"boss-director-http": {
  "serverUrl": "http://localhost:8002/mcp",
  "type": "http"
}
```

**Verify** the JSON is valid after editing:
```bash
python3 -c "import json; json.load(open('/home/mohit/.config/Antigravity/User/mcp.json')); print('JSON valid')"
```

---

## SECTION 3 — Test Boss stdio MCP directly

Run this to confirm the stdio server works end-to-end:

```bash
echo '{"jsonrpc":"2.0","method":"tools/list","id":1}' | timeout 5 \
  /home/mohit/langgraph-env/bin/python /home/mohit/Desktop/director/mcp_server_stdio.py
```

Expected output must contain all 4 tools:
- `run_task`
- `get_status`
- `list_sessions`
- `get_last_result`

Then test `get_status` tool call:
```bash
echo '{"jsonrpc":"2.0","method":"tools/call","id":2,"params":{"name":"get_status","arguments":{}}}' | \
  timeout 30 /home/mohit/langgraph-env/bin/python /home/mohit/Desktop/director/mcp_server_stdio.py
```

Expected: response containing healthcheck output with `Critical: 2/2 OK`.

---

## SECTION 4 — Test agy (Office 2) works with the Boss System

Run agy directly to confirm it's functional:
```bash
source ~/.config/boss-system/load-keys.sh 2>/dev/null || true
agy --dangerously-skip-permissions --prompt "What is 2 + 2? Answer in one line." 2>&1 | head -20
```

Expected: agy responds with "4" or similar. Should complete in under 60 seconds.

If agy hangs after 60s, kill it and record FAIL with the error.

---

## SECTION 5 — End-to-end Boss AI test (updated system)

Run the full pipeline with a real task that creates a file:

```bash
cd /home/mohit/Desktop/director
/home/mohit/langgraph-env/bin/python boss.py \
  "create a file called antigravity_test.txt containing the text AGY_BOSS_CONNECTED"
```

Wait for completion (up to 10 minutes).

**Then verify:**
```bash
cat /home/mohit/Desktop/director/antigravity_test.txt
```
Must contain: `AGY_BOSS_CONNECTED`

**Check director log for review-retry loop firing:**
```bash
grep -E "REVIEW|RETRY|TASK RESULT" /home/mohit/Desktop/director/boss-system/logs/director.log | tail -20
```

---

## SECTION 6 — Run healthcheck to confirm nothing broke

```bash
/home/mohit/langgraph-env/bin/python /home/mohit/Desktop/director/healthcheck.py
```

Must show: `Critical: 2/2 OK`

---

## DONE — Write ANTIGRAVITY_TEST_DONE.md

Create `/home/mohit/Desktop/director/ANTIGRAVITY_TEST_DONE.md` with:

```markdown
# ANTIGRAVITY MCP TEST RESULTS

## Section 1 — boss-mcp.service
[paste curl output]
Status: PASS / FAIL

## Section 2 — mcp.json updated
[confirm entries added, paste JSON validation output]
Status: PASS / FAIL

## Section 3 — stdio MCP test
[paste tools/list output]
[paste get_status output]
Status: PASS / FAIL

## Section 4 — agy direct test
[paste agy response]
Status: PASS / FAIL

## Section 5 — Boss AI end-to-end
[paste boss.py output]
[paste cat antigravity_test.txt]
[paste REVIEW/RETRY log lines]
Status: PASS / FAIL

## Section 6 — healthcheck
[paste healthcheck output]
Status: PASS / FAIL

## Overall: PASS / FAIL
[honest conclusion — what worked, what needs more work]
```
