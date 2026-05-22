# SOTA Specification: WebSocket Human-in-the-Loop (HITL) Interactive Gate

## 1. Objective
Establish a real-time, WebSocket-based approval and interactive patch gate that halts agent execution when high-risk operations are identified, allowing a user to inspect, modify, or approve/deny tool schemas.

## 2. Interaction Flow
```
[Agent Node] ──► (State: PAUSED) ──► WebSocket Send ──► [Web Dashboard UI]
                                                               │
[Agent Node] ◄── (State: RESUME) ◄── WebSocket Recv ◄── [User Approval/Edit]
```

## 3. Communication Protocol Schemas

### Server Notification: Pause for Approval
Sent by the Director when hitting a high-risk gate or requesting input:
```json
{
  "event": "gate/pause",
  "session_id": "sess_8923a1bc",
  "gate_name": "execute_node",
  "reason": "High-risk command execution detected: 'rm -rf /tmp/test'",
  "schema": {
    "type": "object",
    "properties": {
      "command": {"type": "string", "value": "rm -rf /tmp/test"},
      "cwd": {"type": "string", "value": "/home/mohit/Desktop/director"}
    }
  }
}
```

### Client Response: Resume Action
Sent by the user to approve, deny, or alter the execution state:
```json
{
  "event": "gate/resume",
  "session_id": "sess_8923a1bc",
  "decision": "APPROVED", 
  "patched_args": {
    "command": "rm -rf /home/mohit/Desktop/director/scratch/test",
    "cwd": "/home/mohit/Desktop/director"
  }
}
```

## 4. Python WebSocket Gate Implementation

```python
import asyncio
import websockets
import json
from typing import Dict, Any

class HITLWebSocketGate:
    def __init__(self, host: str = "localhost", port: int = 8766):
        self.host = host
        self.port = port
        self.active_sessions: Dict[str, asyncio.Event] = {}
        self.decisions: Dict[str, Dict[str, Any]] = {}

    async def start(self):
        """Start the WebSocket handler."""
        async with websockets.serve(self._handler, self.host, self.port):
            await asyncio.Future()  # run forever

    async def _handler(self, websocket, path):
        async for message in websocket:
            try:
                data = json.loads(message)
                event = data.get("event")
                session_id = data.get("session_id")
                
                if event == "gate/resume" and session_id in self.active_sessions:
                    self.decisions[session_id] = {
                        "decision": data.get("decision"),
                        "patched_args": data.get("patched_args")
                    }
                    self.active_sessions[session_id].set()  # Unlock gate
            except Exception as e:
                print(f"WS Error: {e}")

    async def request_approval(self, session_id: str, gate_name: str, reason: str, schema: dict) -> dict:
        """Halts code execution until websocket payload triggers the session event."""
        self.active_sessions[session_id] = asyncio.Event()
        
        # In actual execution, this would broadcast the gate/pause event to connected websockets
        print(f"[PAUSED] Session {session_id} waiting on approval for: {reason}")
        
        await self.active_sessions[session_id].wait()  # Block until event is set
        
        # Clean up
        self.active_sessions.pop(session_id)
        return self.decisions.pop(session_id)
```

## 5. Verification & Acceptance Criteria
- [ ] Running a high-risk task pauses the engine instantly and halts state transitions.
- [ ] Modification of input parameters via socket correctly updates the agent context payload.
- [ ] Denying execution forces the director into safe-exit or repair mode immediately.
