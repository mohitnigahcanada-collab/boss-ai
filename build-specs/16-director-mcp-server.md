# Spec: Director MCP Server — Phone Access via Claude.ai

## What gets built
1. `~/Desktop/director/director_mcp_server.py` — MCP server exposing Director as tools
2. `mcp` package installed in `~/langgraph-env/`
3. Claude.ai on phone connects → chats naturally → Director executes

## The Big Picture
```
Phone → claude.ai app → MCP Server (Tailscale: 100.88.189.53:8002) → Director → Offices
```
No custom UI. Claude.ai IS the UI. You talk to Claude, Claude calls Director tools.

---

## Step A: Install MCP SDK

```bash
~/langgraph-env/bin/pip install mcp
```

Verify:
```bash
~/langgraph-env/bin/python -c "import mcp; print('mcp OK')"
```

---

## Step B: ~/Desktop/director/director_mcp_server.py (NEW)

### Constants
```python
DIRECTOR_DIR = Path(__file__).resolve().parent
PORT = 8002
HOST = "0.0.0.0"  # binds all interfaces including Tailscale
```

### Imports
```python
import asyncio, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))

from mcp.server import Server
from mcp.server.sse import SseServerTransport
from mcp.types import Tool, TextContent
from starlette.applications import Starlette
from starlette.routing import Route
import uvicorn
```

Note: `uvicorn` and `starlette` are already in langgraph-env. `mcp` brings the rest.

---

### Server setup
```python
app = Server("director-mcp")
```

---

### Tool 1: run_task

```python
@app.call_tool()
async def call_tool(name: str, arguments: dict):
    if name == "run_task":
        goal = arguments.get("goal", "").strip()
        if not goal:
            return [TextContent(type="text", text="Error: goal is required")]
        try:
            import director
            state = await asyncio.to_thread(director.run, goal)
            result = state.get("result", "No result")
            office = state.get("office", "unknown")
            return [TextContent(type="text", text=f"Office used: {office}\n\nResult:\n{result}")]
        except Exception as e:
            return [TextContent(type="text", text=f"Error: {e}")]
```

### Tool 2: run_mission

```python
    elif name == "run_mission":
        goal = arguments.get("goal", "").strip()
        if not goal:
            return [TextContent(type="text", text="Error: goal is required")]
        try:
            import mission_runner
            results = await asyncio.to_thread(mission_runner.run_mission, goal, False)
            lines = [f"Mission: {goal}", f"Steps completed: {len(results)}", ""]
            for r in results:
                lines.append(f"Step {r['step']} [{r['office']}]: {str(r['result'])[:300]}")
            return [TextContent(type="text", text="\n".join(lines))]
        except Exception as e:
            return [TextContent(type="text", text=f"Error: {e}")]
```

### Tool 3: get_status

```python
    elif name == "get_status":
        try:
            from pathlib import Path
            import json as _json
            mission_file = DIRECTOR_DIR / "boss-system" / "missions" / "current.md"
            mission = mission_file.read_text() if mission_file.exists() else "No active mission"
            weights_file = DIRECTOR_DIR / "boss-system" / "router_weights.json"
            weights = _json.loads(weights_file.read_text()) if weights_file.exists() else {}
            text = f"## Current Mission\n{mission[:500]}\n\n## Router Weights\n{_json.dumps(weights, indent=2)}"
            return [TextContent(type="text", text=text)]
        except Exception as e:
            return [TextContent(type="text", text=f"Error: {e}")]
```

### Tool 4: get_lessons

```python
    elif name == "get_lessons":
        try:
            import lesson_store
            data = lesson_store.get_all()
            total = len(data)
            passed = sum(1 for d in data if d.get("success"))
            offices = {}
            for d in data:
                o = d.get("office", "?")
                offices[o] = offices.get(o, 0) + 1
            text = (f"Total lessons: {total}\n"
                    f"Success rate: {passed}/{total}\n"
                    f"By office: {json.dumps(offices)}\n"
                    f"\nLast 3:\n" +
                    "\n".join(str(d) for d in data[-3:]))
            return [TextContent(type="text", text=text)]
        except Exception as e:
            return [TextContent(type="text", text=f"Error: {e}")]
```

### Tool 5: list_offices

```python
    elif name == "list_offices":
        try:
            import router_weights
            info = router_weights.get_weights() if hasattr(router_weights, 'get_weights') else {}
            offices = ["codex", "agy", "opencode", "crew"]
            lines = ["## Office Status"]
            for o in offices:
                w = info.get(o, {})
                lines.append(f"- {o}: success={w.get('success',0)} fail={w.get('fail',0)}")
            return [TextContent(type="text", text="\n".join(lines))]
        except Exception as e:
            return [TextContent(type="text", text=f"Error: {e}")]

    return [TextContent(type="text", text=f"Unknown tool: {name}")]
```

---

### Tool list registration

```python
@app.list_tools()
async def list_tools():
    return [
        Tool(
            name="run_task",
            description="Run a single task through the Director. Use for simple goals. Example: 'fix the login bug in auth.py'",
            inputSchema={"type": "object", "properties": {"goal": {"type": "string", "description": "The task to execute"}}, "required": ["goal"]}
        ),
        Tool(
            name="run_mission",
            description="Run a complex multi-step mission. Director decomposes the goal and routes each step to the best office. Use for big goals.",
            inputSchema={"type": "object", "properties": {"goal": {"type": "string", "description": "The complex goal to decompose and execute"}}, "required": ["goal"]}
        ),
        Tool(
            name="get_status",
            description="Get current mission status and router weights.",
            inputSchema={"type": "object", "properties": {}}
        ),
        Tool(
            name="get_lessons",
            description="Get what the system has learned — task history, success rates, office performance.",
            inputSchema={"type": "object", "properties": {}}
        ),
        Tool(
            name="list_offices",
            description="List all available offices and their current success/fail stats.",
            inputSchema={"type": "object", "properties": {}}
        ),
    ]
```

---

### HTTP server with SSE transport

```python
async def main():
    sse = SseServerTransport("/messages")

    async def handle_sse(request):
        async with sse.connect_sse(request.scope, request.receive, request._send) as streams:
            await app.run(streams[0], streams[1], app.create_initialization_options())

    async def handle_messages(request):
        await sse.handle_post_message(request.scope, request.receive, request._send)

    starlette_app = Starlette(routes=[
        Route("/sse", endpoint=handle_sse),
        Route("/messages", endpoint=handle_messages, methods=["POST"]),
        Route("/health", endpoint=lambda r: __import__('starlette.responses', fromlist=['JSONResponse']).JSONResponse({"ok": True})),
    ])

    print(f"Director MCP Server → http://{HOST}:{PORT}/sse")
    print(f"Tailscale URL      → http://100.88.189.53:{PORT}/sse")
    print(f"Add to Claude.ai   → Settings → MCP → http://100.88.189.53:{PORT}/sse")
    config = uvicorn.Config(starlette_app, host=HOST, port=PORT, log_level="warning")
    server = uvicorn.Server(config)
    await server.serve()

if __name__ == "__main__":
    asyncio.run(main())
```

---

## Step C: Verification

```bash
cd ~/Desktop/director

# Syntax check
~/langgraph-env/bin/python -c "import ast; ast.parse(open('director_mcp_server.py').read()); print('syntax OK')"

# Start server (background)
~/langgraph-env/bin/python director_mcp_server.py &
MCP_PID=$!
sleep 3

# Health check
~/langgraph-env/bin/python -c "
import urllib.request, json
r = urllib.request.urlopen('http://localhost:8002/health')
d = json.loads(r.read())
assert d.get('ok') == True
print('MCP server health OK:', d)
"

kill $MCP_PID 2>/dev/null
echo "director_mcp_server PASS"
```

---

## Step D: How to Connect Claude.ai on Phone

After server is running:
1. Open **Claude.ai** on phone (or browser)
2. Go to **Settings → Integrations → MCP Servers** (or Developer → MCP)
3. Add server URL: `http://100.88.189.53:8002/sse`
4. Name it: `Boss System Director`
5. Save → Claude now has Director tools

Then just chat:
- "run a task: fix the slow API endpoint in server.py"
- "run a mission: build a complete test suite for the auth module"
- "what has the system learned so far?"
- "list the offices and their stats"

Claude will call the right MCP tool automatically based on your message.

---

## Done condition
Server starts, `/health` returns `{"ok": true}`, SSE endpoint at `/sse` responds.
Then add to Claude.ai and test: ask Claude to "get status" — it should call the MCP tool and return Director status.
