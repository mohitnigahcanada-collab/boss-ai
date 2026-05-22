#!/usr/bin/env python3
"""Director MCP Server — exposes Boss System as MCP tools for Claude.ai."""
import asyncio
import contextlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from mcp.server import Server
from mcp.server.streamable_http_manager import StreamableHTTPSessionManager
from mcp.types import Tool, TextContent
from starlette.applications import Starlette
from starlette.routing import Route, Mount
from starlette.responses import JSONResponse
import uvicorn

DIRECTOR_DIR = Path(__file__).resolve().parent
PORT = 8002
HOST = "0.0.0.0"

app = Server("director-mcp")

CLIENT_PROFILES = {
    "codex": {"default_office": "codex"},
    "claude": {"default_office": "opencode"},
    "gemini": {"default_office": "agy"},
    "cline": {"default_office": "opencode"},
    "agy": {"default_office": "agy"},
    "opencode": {"default_office": "opencode"},
}

VALID_OFFICES = {"codex", "agy", "opencode", "director", "crew"}


def _clean_choice(value: object, allowed: set[str]) -> str:
    text = str(value or "").strip().lower()
    return text if text in allowed else ""


def _routing_context(arguments: dict) -> tuple[str, str]:
    client = _clean_choice(arguments.get("client"), set(CLIENT_PROFILES))
    preferred_office = _clean_choice(arguments.get("preferred_office"), VALID_OFFICES)
    if not preferred_office and client:
        preferred_office = CLIENT_PROFILES[client]["default_office"]
    return client, preferred_office


ROUTING_PROPERTIES = {
    "goal": {"type": "string", "description": "The task or mission to execute"},
    "client": {
        "type": "string",
        "description": "Optional caller identity: codex, claude, gemini, cline, agy, or opencode",
    },
    "preferred_office": {
        "type": "string",
        "description": "Optional routing hint: codex, agy, opencode, director, or crew",
    },
}


@app.call_tool()
async def call_tool(name: str, arguments: dict):
    if name == "run_task":
        goal = arguments.get("goal", "").strip()
        if not goal:
            return [TextContent(type="text", text="Error: goal is required")]
        client, preferred_office = _routing_context(arguments)
        try:
            import director
            state = await asyncio.to_thread(
                director.run,
                goal,
                client=client,
                preferred_office=preferred_office,
            )
            result = state.get("result", "No result")
            office = state.get("office", "unknown")
            requested_by = client or "unspecified"
            return [TextContent(type="text", text=f"Requested by: {requested_by}\nOffice used: {office}\n\nResult:\n{result}")]
        except Exception as e:
            return [TextContent(type="text", text=f"Error: {e}")]

    elif name == "run_mission":
        goal = arguments.get("goal", "").strip()
        if not goal:
            return [TextContent(type="text", text="Error: goal is required")]
        client, preferred_office = _routing_context(arguments)
        try:
            import mission_runner
            results = await asyncio.to_thread(
                mission_runner.run_mission,
                goal,
                False,
                client,
                preferred_office,
            )
            requested_by = client or "unspecified"
            lines = [f"Mission: {goal}", f"Requested by: {requested_by}", f"Steps completed: {len(results)}", ""]
            for r in results:
                lines.append(f"Step {r['step']} [{r['office']}]: {str(r['result'])[:300]}")
            return [TextContent(type="text", text="\n".join(lines))]
        except Exception as e:
            return [TextContent(type="text", text=f"Error: {e}")]

    elif name == "get_status":
        try:
            mission_file = DIRECTOR_DIR / "boss-system" / "missions" / "current.md"
            mission = mission_file.read_text() if mission_file.exists() else "No active mission"
            weights_file = DIRECTOR_DIR / "boss-system" / "router_weights.json"
            weights = json.loads(weights_file.read_text()) if weights_file.exists() else {}
            text = f"## Current Mission\n{mission[:500]}\n\n## Router Weights\n{json.dumps(weights, indent=2)}"
            return [TextContent(type="text", text=text)]
        except Exception as e:
            return [TextContent(type="text", text=f"Error: {e}")]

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

    elif name == "list_offices":
        try:
            import router_weights
            info = router_weights.get_weights() if hasattr(router_weights, 'get_weights') else {}
            offices = ["codex", "agy", "opencode", "crew"]
            lines = ["## Office Status"]
            for o in offices:
                w = info.get(o, {})
                lines.append(f"- {o}: success={w.get('success', 0)} fail={w.get('fail', 0)}")
            return [TextContent(type="text", text="\n".join(lines))]
        except Exception as e:
            return [TextContent(type="text", text=f"Error: {e}")]

    elif name == "scan_project":
        path = Path(arguments.get("path", "")).expanduser()
        if not path.exists():
            return [TextContent(type="text", text=f"Path not found: {path}")]
        lines = [f"## Project: {path}", ""]
        for f in sorted(path.rglob("*")):
            if f.is_file() and ".git" not in str(f) and "__pycache__" not in str(f):
                rel = f.relative_to(path)
                size = f.stat().st_size
                lines.append(f"  {rel}  ({size} bytes)")
            if len(lines) > 100:
                lines.append("  ... (truncated at 100 files)")
                break
        return [TextContent(type="text", text="\n".join(lines))]

    elif name == "read_file":
        path = Path(arguments.get("path", "")).expanduser()
        max_lines = int(arguments.get("max_lines", 100))
        if not path.exists():
            return [TextContent(type="text", text=f"File not found: {path}")]
        lines = path.read_text(errors="replace").splitlines()[:max_lines]
        content = "\n".join(lines)
        truncated = " (truncated)" if len(path.read_text().splitlines()) > max_lines else ""
        return [TextContent(type="text", text=f"## {path}{truncated}\n\n{content}")]

    elif name == "save_goal":
        goal = arguments.get("goal", "").strip()
        priority = int(arguments.get("priority", 2))
        goals_file = DIRECTOR_DIR / "boss-system" / "goals_queue.json"
        goals_file.parent.mkdir(parents=True, exist_ok=True)
        import time as _time
        goals = json.loads(goals_file.read_text()) if goals_file.exists() else []
        goals.append({"goal": goal, "priority": priority, "status": "pending",
                      "created": _time.strftime("%Y-%m-%dT%H:%M:%S")})
        goals.sort(key=lambda x: x["priority"])
        goals_file.write_text(json.dumps(goals, indent=2))
        return [TextContent(type="text", text=f"Goal saved (priority {priority}): {goal}\nQueue now has {len(goals)} goals.")]

    elif name == "get_pending_goals":
        goals_file = DIRECTOR_DIR / "boss-system" / "goals_queue.json"
        if not goals_file.exists():
            return [TextContent(type="text", text="No goals in queue.")]
        goals = json.loads(goals_file.read_text())
        pending = [g for g in goals if g.get("status") == "pending"]
        if not pending:
            return [TextContent(type="text", text="No pending goals. Queue is clear.")]
        lines = [f"## Pending Goals ({len(pending)})"]
        for i, g in enumerate(pending, 1):
            lines.append(f"{i}. [P{g['priority']}] {g['goal']}  (added {g['created']})")
        return [TextContent(type="text", text="\n".join(lines))]

    elif name == "get_mission_history":
        n = int(arguments.get("n", 5))
        try:
            import lesson_store
            data = lesson_store.get_all()[-n:]
            if not data:
                return [TextContent(type="text", text="No mission history yet.")]
            lines = [f"## Last {len(data)} Missions"]
            for d in reversed(data):
                status = "✅" if d.get("success") else "❌"
                lines.append(f"{status} [{d.get('office','?')}] {d.get('task','?')[:80]}")
            return [TextContent(type="text", text="\n".join(lines))]
        except Exception as e:
            return [TextContent(type="text", text=f"Error: {e}")]

    elif name == "run_healthcheck":
        import subprocess
        result = subprocess.run(
            [sys.executable, str(DIRECTOR_DIR / "healthcheck.py")],
            capture_output=True, text=True, timeout=30, cwd=str(DIRECTOR_DIR)
        )
        output = (result.stdout + result.stderr)[:1500]
        return [TextContent(type="text", text=f"## Health Check\n\n{output}")]

    elif name == "trigger_self_upgrade":
        import subprocess
        result = subprocess.run(
            [sys.executable, str(DIRECTOR_DIR / "self_upgrade.py")],
            capture_output=True, text=True, timeout=300, cwd=str(DIRECTOR_DIR)
        )
        output = (result.stdout + result.stderr)[-2000:]
        return [TextContent(type="text", text=f"## Self-Upgrade Result\n\n{output}")]

    return [TextContent(type="text", text=f"Unknown tool: {name}")]


@app.list_tools()
async def list_tools():
    return [
        Tool(
            name="run_task",
            description="Run a single task through the Director. Use for simple goals. Example: 'fix the login bug in auth.py'",
            inputSchema={"type": "object", "properties": ROUTING_PROPERTIES, "required": ["goal"]}
        ),
        Tool(
            name="run_mission",
            description="Run a complex multi-step mission. Director decomposes the goal and routes each step to the best office. Use for big goals.",
            inputSchema={"type": "object", "properties": ROUTING_PROPERTIES, "required": ["goal"]}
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
        Tool(
            name="scan_project",
            description="Scan a project directory and return file structure + sizes. Call this BEFORE planning any task so you understand what you're working with.",
            inputSchema={"type": "object", "properties": {"path": {"type": "string", "description": "Absolute path to the project directory"}}, "required": ["path"]}
        ),
        Tool(
            name="read_file",
            description="Read the contents of a specific file. Use when you need to understand existing code before planning changes.",
            inputSchema={"type": "object", "properties": {"path": {"type": "string", "description": "Absolute path to the file"}, "max_lines": {"type": "integer", "description": "Max lines to return (default 100)"}}, "required": ["path"]}
        ),
        Tool(
            name="save_goal",
            description="Save a long-term goal to the persistent goal queue. Use when the user gives a goal that spans multiple sessions.",
            inputSchema={"type": "object", "properties": {"goal": {"type": "string", "description": "The goal to save"}, "priority": {"type": "integer", "description": "1=urgent, 2=normal, 3=low (default 2)"}}, "required": ["goal"]}
        ),
        Tool(
            name="get_pending_goals",
            description="Get all pending goals from the goal queue. Call at start of session to resume previous work.",
            inputSchema={"type": "object", "properties": {}}
        ),
        Tool(
            name="get_mission_history",
            description="Get the last N completed missions and their outcomes. Use for morning briefings or to check what ran overnight.",
            inputSchema={"type": "object", "properties": {"n": {"type": "integer", "description": "Number of recent missions to return (default 5)"}}}
        ),
        Tool(
            name="run_healthcheck",
            description="Run a full system health check. Returns green/red status for all services. Call when something seems wrong.",
            inputSchema={"type": "object", "properties": {}}
        ),
        Tool(
            name="trigger_self_upgrade",
            description="Trigger the system self-upgrade loop. System will run TASKS_PHASE2, generate TASKS_PHASE3, and build new modules. Takes 2-5 minutes.",
            inputSchema={"type": "object", "properties": {}}
        ),
    ]


session_manager = StreamableHTTPSessionManager(app=app, stateless=True)


@contextlib.asynccontextmanager
async def lifespan(starlette_app):
    async with session_manager.run():
        yield


async def handle_health(request):
    return JSONResponse({"ok": True})


starlette_app = Starlette(
    lifespan=lifespan,
    routes=[
        Mount("/mcp", app=session_manager.handle_request),
        Route("/health", endpoint=handle_health),
    ],
)


async def main():
    if "--stdio" in sys.argv:
        from mcp.server.stdio import stdio_server
        async with stdio_server() as (read_stream, write_stream):
            await app.run(
                read_stream,
                write_stream,
                app.create_initialization_options()
            )
    else:
        print(f"Director MCP Server → http://{HOST}:{PORT}/mcp")
        print(f"Tailscale URL      → http://100.88.189.53:{PORT}/mcp")
        print(f"Add to Claude.ai   → Settings → MCP → http://100.88.189.53:{PORT}/mcp")
        config = uvicorn.Config(starlette_app, host=HOST, port=PORT, log_level="warning")
        server = uvicorn.Server(config)
        await server.serve()


if __name__ == "__main__":
    asyncio.run(main())
