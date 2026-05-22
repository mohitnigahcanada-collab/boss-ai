"""Agent Bus – Multi‑Agent Messaging (SOTA‑4).
Provides an async in‑process message bus that routes JSON payloads between
named agents. All traffic is logged to ``boss-system/logs/agent_bus.jsonl``.
"""

import asyncio
import json
from pathlib import Path
from typing import Dict, Any, Callable

LOG_PATH = Path(__file__).resolve().parent / "boss-system" / "logs" / "agent_bus.jsonl"
LOG_PATH.parent.mkdir(parents=True, exist_ok=True)


class AgentNode:
    def __init__(self, name: str, bus: "MessageBus"):
        self.name = name
        self.bus = bus
        self.queue: asyncio.Queue[Dict[str, Any]] = asyncio.Queue()
        self.bus.register(self)

    async def send(self, recipient: str, payload: Dict[str, Any]):
        payload = {**payload, "sender": self.name, "recipient": recipient}
        await self.bus.route(payload)

    async def receive_loop(self, handler: Callable[[Dict[str, Any]], Any]):
        while True:
            msg = await self.queue.get()
            try:
                await handler(msg)
            finally:
                self.queue.task_done()


class MessageBus:
    def __init__(self):
        self.nodes: Dict[str, AgentNode] = {}

    def register(self, node: AgentNode):
        self.nodes[node.name] = node

    async def route(self, payload: Dict[str, Any]):
        recipient = payload.get("recipient")
        # Log the message
        LOG_PATH.open("a", encoding="utf-8").write(json.dumps(payload) + "\n")
        if recipient in self.nodes:
            await self.nodes[recipient].queue.put(payload)
        else:
            # Silently drop unknown recipient – in real system we would error
            pass

# Helper to launch a simple three‑agent demo (researcher → programmer → reviewer)
async def demo_multi_task(goals: list[str]):
    bus = MessageBus()
    researcher = AgentNode("researcher", bus)
    programmer = AgentNode("programmer", bus)
    reviewer = AgentNode("reviewer", bus)

    async def handle_research(msg):
        # Forward to programmer with a simple analysis result
        await researcher.send("programmer", {"task": msg["goal"], "analysis": f"found {{len(msg['goal'])}} chars"})

    async def handle_programmer(msg):
        # Forward to reviewer with a dummy code suggestion
        await programmer.send("reviewer", {"code": f"# code for {msg['task']}"})

    async def handle_reviewer(msg):
        # Final step – just print the review result for demo purposes
        print("Review result:", msg.get("code"))

    # Register handlers
    asyncio.create_task(researcher.receive_loop(handle_research))
    asyncio.create_task(programmer.receive_loop(handle_programmer))
    asyncio.create_task(reviewer.receive_loop(handle_reviewer))

    for g in goals:
        await researcher.send("programmer", {"goal": g})
    # Give tasks time to propagate
    await asyncio.sleep(0.5)

if __name__ == "__main__":
    import sys
    asyncio.run(demo_multi_task(sys.argv[1:]))
