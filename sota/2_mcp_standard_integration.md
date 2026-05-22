# SOTA Specification: Standard MCP Client/Server Integration

## 1. Objective
Establish a strict Model Context Protocol (MCP) framework based on JSON-RPC to natively expose, register, and invoke system capabilities and tools across all LLM backends.

## 2. Communication Topology
```
[Director App / Agent] ◄─── JSON-RPC 2.0 (stdio) ───► [MCP Server Module]
```

## 3. JSON-RPC Protocol Schemas

### Request: List Tools
```json
{
  "jsonrpc": "2.0",
  "method": "tools/list",
  "id": 1
}
```

### Response: List Tools
```json
{
  "jsonrpc": "2.0",
  "result": {
    "tools": [
      {
        "name": "read_file",
        "description": "Read file contents from local filesystem safely",
        "inputSchema": {
          "type": "object",
          "properties": {
            "path": {"type": "string", "description": "Absolute path to file"}
          },
          "required": ["path"]
        }
      }
    ]
  },
  "id": 1
}
```

### Request: Call Tool
```json
{
  "jsonrpc": "2.0",
  "method": "tools/call",
  "params": {
    "name": "read_file",
    "arguments": {
      "path": "/home/mohit/Desktop/director/sota/1_graph_state_persistence.md"
    }
  },
  "id": 2
}
```

## 4. MCP Python Implementation Template

```python
import sys
import json
from typing import Callable, Dict, Any

class MCPServer:
    def __init__(self):
        self.tools: Dict[str, Callable] = {}

    def register_tool(self, name: str, fn: Callable):
        self.tools[name] = fn

    def run(self):
        """Standard stdio communication loop."""
        for line in sys.stdin:
            if not line.strip():
                continue
            try:
                req = json.loads(line)
                method = req.get("method")
                req_id = req.get("id")
                
                if method == "tools/list":
                    self.send_response(req_id, {"tools": [
                        {"name": name, "description": fn.__doc__ or ""}
                        for name, fn in self.tools.items()
                    ]})
                elif method == "tools/call":
                    params = req.get("params", {})
                    tool_name = params.get("name")
                    args = params.get("arguments", {})
                    
                    if tool_name in self.tools:
                        result = self.tools[tool_name](**args)
                        self.send_response(req_id, {"content": [{"type": "text", "text": str(result)}]})
                    else:
                        self.send_error(req_id, -32601, f"Tool '{tool_name}' not found")
            except Exception as e:
                self.send_error(None, -32603, f"Internal JSON-RPC Error: {e}")

    def send_response(self, req_id: Any, result: Any):
        sys.stdout.write(json.dumps({"jsonrpc": "2.0", "result": result, "id": req_id}) + "\n")
        sys.stdout.flush()

    def send_error(self, req_id: Any, code: int, message: str):
        sys.stdout.write(json.dumps({"jsonrpc": "2.0", "error": {"code": code, "message": message}, "id": req_id}) + "\n")
        sys.stdout.flush()
```

## 5. Verification & Acceptance Criteria
- [ ] Compliance with standard MCP inspector client verification.
- [ ] Stdout/stdin channel handles heavy binary assets and text buffers without data truncation.
- [ ] Tool execution returns errors correctly using JSON-RPC error codes.
