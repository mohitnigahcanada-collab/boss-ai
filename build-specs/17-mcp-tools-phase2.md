# Spec: MCP Tools Phase 2 — Full Situational Awareness

## What gets built
Add 7 new tools to the existing `director_mcp_server.py`.
These give Claude.ai full awareness of the codebase, goal queue, and system history.

---

## New Tools to Add

### Tool 6: scan_project

```python
Tool(
    name="scan_project",
    description="Scan a project directory and return file structure + sizes. Call this BEFORE planning any task so you understand what you're working with.",
    inputSchema={
        "type": "object",
        "properties": {
            "path": {"type": "string", "description": "Absolute path to the project directory"}
        },
        "required": ["path"]
    }
)
```

Implementation:
```python
if name == "scan_project":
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
```

---

### Tool 7: read_file

```python
Tool(
    name="read_file",
    description="Read the contents of a specific file. Use when you need to understand existing code before planning changes.",
    inputSchema={
        "type": "object",
        "properties": {
            "path": {"type": "string", "description": "Absolute path to the file"},
            "max_lines": {"type": "integer", "description": "Max lines to return (default 100)"}
        },
        "required": ["path"]
    }
)
```

Implementation:
```python
elif name == "read_file":
    path = Path(arguments.get("path", "")).expanduser()
    max_lines = int(arguments.get("max_lines", 100))
    if not path.exists():
        return [TextContent(type="text", text=f"File not found: {path}")]
    lines = path.read_text(errors="replace").splitlines()[:max_lines]
    content = "\n".join(lines)
    truncated = " (truncated)" if len(path.read_text().splitlines()) > max_lines else ""
    return [TextContent(type="text", text=f"## {path}{truncated}\n\n{content}")]
```

---

### Tool 8: save_goal

```python
Tool(
    name="save_goal",
    description="Save a long-term goal to the persistent goal queue. Use when the user gives a goal that spans multiple sessions.",
    inputSchema={
        "type": "object",
        "properties": {
            "goal": {"type": "string", "description": "The goal to save"},
            "priority": {"type": "integer", "description": "1=urgent, 2=normal, 3=low (default 2)"}
        },
        "required": ["goal"]
    }
)
```

Implementation:
```python
elif name == "save_goal":
    goal = arguments.get("goal", "").strip()
    priority = int(arguments.get("priority", 2))
    goals_file = DIRECTOR_DIR / "boss-system" / "goals_queue.json"
    goals_file.parent.mkdir(parents=True, exist_ok=True)
    import json as _json, time
    goals = _json.loads(goals_file.read_text()) if goals_file.exists() else []
    goals.append({"goal": goal, "priority": priority, "status": "pending",
                  "created": time.strftime("%Y-%m-%dT%H:%M:%S")})
    goals.sort(key=lambda x: x["priority"])
    goals_file.write_text(_json.dumps(goals, indent=2))
    return [TextContent(type="text", text=f"Goal saved (priority {priority}): {goal}\nQueue now has {len(goals)} goals.")]
```

---

### Tool 9: get_pending_goals

```python
Tool(
    name="get_pending_goals",
    description="Get all pending goals from the goal queue. Call at start of session to resume previous work.",
    inputSchema={"type": "object", "properties": {}}
)
```

Implementation:
```python
elif name == "get_pending_goals":
    import json as _json
    goals_file = DIRECTOR_DIR / "boss-system" / "goals_queue.json"
    if not goals_file.exists():
        return [TextContent(type="text", text="No goals in queue.")]
    goals = _json.loads(goals_file.read_text())
    pending = [g for g in goals if g.get("status") == "pending"]
    if not pending:
        return [TextContent(type="text", text="No pending goals. Queue is clear.")]
    lines = [f"## Pending Goals ({len(pending)})"]
    for i, g in enumerate(pending, 1):
        lines.append(f"{i}. [P{g['priority']}] {g['goal']}  (added {g['created']})")
    return [TextContent(type="text", text="\n".join(lines))]
```

---

### Tool 10: get_mission_history

```python
Tool(
    name="get_mission_history",
    description="Get the last N completed missions and their outcomes. Use for morning briefings or to check what ran overnight.",
    inputSchema={
        "type": "object",
        "properties": {
            "n": {"type": "integer", "description": "Number of recent missions to return (default 5)"}
        }
    }
)
```

Implementation:
```python
elif name == "get_mission_history":
    import json as _json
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
```

---

### Tool 11: run_healthcheck

```python
Tool(
    name="run_healthcheck",
    description="Run a full system health check. Returns green/red status for all services. Call when something seems wrong.",
    inputSchema={"type": "object", "properties": {}}
)
```

Implementation:
```python
elif name == "run_healthcheck":
    import subprocess, sys
    result = subprocess.run(
        [sys.executable, str(DIRECTOR_DIR / "healthcheck.py")],
        capture_output=True, text=True, timeout=30, cwd=str(DIRECTOR_DIR)
    )
    output = (result.stdout + result.stderr)[:1500]
    return [TextContent(type="text", text=f"## Health Check\n\n{output}")]
```

---

### Tool 12: trigger_self_upgrade

```python
Tool(
    name="trigger_self_upgrade",
    description="Trigger the system self-upgrade loop. System will run TASKS_PHASE2, generate TASKS_PHASE3, and build new modules. Takes 2-5 minutes.",
    inputSchema={"type": "object", "properties": {}}
)
```

Implementation:
```python
elif name == "trigger_self_upgrade":
    import subprocess, sys
    result = subprocess.run(
        [sys.executable, str(DIRECTOR_DIR / "self_upgrade.py")],
        capture_output=True, text=True, timeout=300, cwd=str(DIRECTOR_DIR)
    )
    output = (result.stdout + result.stderr)[-2000:]
    return [TextContent(type="text", text=f"## Self-Upgrade Result\n\n{output}")]
```

---

## Where to add these in director_mcp_server.py

1. Add all Tool() entries to the `list_tools()` return list
2. Add all `elif name == "..."` blocks inside the `call_tool()` function
3. Keep the final `return [TextContent(type="text", text=f"Unknown tool: {name}")]` at the bottom

---

## Verification

```bash
cd ~/Desktop/director
~/langgraph-env/bin/python -c "import ast; ast.parse(open('director_mcp_server.py').read()); print('syntax OK')"

# Start and check tool count
~/langgraph-env/bin/python director_mcp_server.py &
MCP_PID=$!
sleep 3
~/langgraph-env/bin/python -c "
import urllib.request, json
r = urllib.request.urlopen('http://localhost:8002/health')
print('health OK:', json.loads(r.read()))
"
kill $MCP_PID
echo "Phase 2 tools PASS"
```

## Done condition
`director_mcp_server.py` has 12 tools total (5 original + 7 new), syntax passes, server starts.
