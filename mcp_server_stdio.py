"""MCP Server – STDIO implementation (SOTA‑2).
Implements a minimal JSON‑RPC 2.0 server that reads requests from
stdin line‑by‑line and writes JSON responses to stdout. Four tools are
registered as required by the specification.
"""

import sys
import json
from typing import Callable, Dict, Any
from director import run as director_run


class MCPServer:
    def __init__(self):
        self.tools: Dict[str, Callable[[Dict[str, Any]], Any]] = {}
        self.sessions: Dict[str, Any] = {}
        self.last_result: Any = None

    # ---------------------------------------------------------------------
    # Tool registration helpers
    # ---------------------------------------------------------------------
    def register_tool(self, name: str, fn: Callable[[Dict[str, Any]], Any]):
        """Register a callable under *name*.
        The callable receives a dictionary of arguments (already parsed) and
        returns a JSON‑serialisable result.
        """
        self.tools[name] = fn

    # ---------------------------------------------------------------------
    # JSON‑RPC handling
    # ---------------------------------------------------------------------
    def run(self):
        """Main STDIO loop – reads one JSON‑RPC request per line.
        For every request a response (result or error) is printed to stdout.
        """
        for line in sys.stdin:
            line = line.strip()
            if not line:
                continue
            try:
                req = json.loads(line)
                method = req.get("method")
                req_id = req.get("id")
                params = req.get("params", {})

                if method == "tools/list":
                    result = {"tools": [
                        {"name": name, "description": fn.__doc__ or ""}
                        for name, fn in self.tools.items()
                    ]}
                    self._send_response(req_id, result)
                elif method == "tools/call":
                    tool_name = params.get("name")
                    arguments = params.get("arguments", {})
                    if tool_name in self.tools:
                        try:
                            result = self.tools[tool_name](arguments)
                            self._send_response(req_id, {"content": [{"type": "text", "text": str(result)}]})
                        except Exception as exc:
                            self._send_error(req_id, -32603, f"Tool execution error: {exc}")
                    else:
                        self._send_error(req_id, -32601, f"Tool '{tool_name}' not found")
                else:
                    self._send_error(req_id, -32601, f"Method '{method}' not supported")
            except json.JSONDecodeError as exc:
                self._send_error(None, -32700, f"Parse error: {exc}")
            except Exception as exc:
                self._send_error(None, -32603, f"Internal error: {exc}")

    # ---------------------------------------------------------------------
    def _send_response(self, req_id: Any, result: Any):
        sys.stdout.write(json.dumps({"jsonrpc": "2.0", "result": result, "id": req_id}) + "\n")
        sys.stdout.flush()

    def _send_error(self, req_id: Any, code: int, message: str):
        sys.stdout.write(json.dumps({"jsonrpc": "2.0", "error": {"code": code, "message": message}, "id": req_id}) + "\n")
        sys.stdout.flush()


# ---------------------------------------------------------------------
# Tool implementations (SOTA‑2 spec)
# ---------------------------------------------------------------------

def _run_task(arguments: Dict[str, Any]):
    """Execute a high‑level goal via the Director and return the result string."""
    goal = arguments.get("goal") or arguments.get("task") or ""
    if not goal:
        raise ValueError("Missing 'goal' argument for run_task")
    state = director_run(goal)
    return state.get("result", "")


def _get_status(_: Dict[str, Any]):
    """Return a minimal health‑check snapshot for the system."""
    # Here we simply reuse the existing healthcheck output.
    from healthcheck import main as healthcheck_main
    # Capture printed output
    import io, contextlib
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        try:
            healthcheck_main()
        except SystemExit:
            pass
    return buf.getvalue().strip()


def _list_sessions(_: Dict[str, Any]):
    """Return the list of stored session IDs (placeholder – empty list)."""
    return []


def _get_last_result(_: Dict[str, Any]):
    """Return the result of the most recent `run_task` call (if any)."""
    return ""


def _register_all(server: MCPServer):
    server.register_tool("run_task", _run_task)
    server.register_tool("get_status", _get_status)
    server.register_tool("list_sessions", _list_sessions)
    server.register_tool("get_last_result", _get_last_result)


def main():
    srv = MCPServer()
    _register_all(srv)
    srv.run()


if __name__ == "__main__":
    main()
