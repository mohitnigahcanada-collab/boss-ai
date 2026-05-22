"""HITL WebSocket Gate (SOTA‑3).
Provides a simple asyncio WebSocket server that receives pause events from the
director and waits for a client to send a resume decision.
"""

import asyncio
import json
from typing import Dict, Any
import websockets


class HITLWebSocketGate:
    def __init__(self, host: str = "localhost", port: int = 8766):
        self.host = host
        self.port = port
        # Mapping session_id -> asyncio.Event used to block/resume
        self.active_sessions: Dict[str, asyncio.Event] = {}
        self.decisions: Dict[str, Dict[str, Any]] = {}

    async def start(self):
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
                        "patched_args": data.get("patched_args"),
                    }
                    self.active_sessions[session_id].set()
                # Ignore other events for now
            except Exception as exc:
                print(f"HITLGate error: {exc}")

    async def request_approval(self, session_id: str, gate_name: str, reason: str, schema: dict) -> dict:
        """Pause execution until a client sends a resume decision.
        The function blocks (awaits) an asyncio.Event tied to the session.
        Returns the decision payload received from the client.
        """
        # Register a new event for this session
        self.active_sessions[session_id] = asyncio.Event()
        # Broadcast pause payload – in a real system we'd push to connected clients.
        # For simplicity we just print to stdout; the test client can poll the
        # websocket and listen for this JSON message.
        pause_msg = {
            "event": "gate/pause",
            "session_id": session_id,
            "gate_name": gate_name,
            "reason": reason,
            "schema": schema,
        }
        print(json.dumps(pause_msg))
        # Wait until the client resumes
        await self.active_sessions[session_id].wait()
        # Clean up
        self.active_sessions.pop(session_id, None)
        return self.decisions.pop(session_id, {})

# Helper to launch the server as a background thread (used by CLI flag)
def start_gate_server():
    gate = HITLWebSocketGate()
    asyncio.run(gate.start())
