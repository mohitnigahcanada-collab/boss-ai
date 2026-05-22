# SOTA Specification: Collaborative Process Multi-Agent Messaging

## 1. Objective
Eliminate heavy WezTerm window/cli shell dependencies by creating a direct, asynchronous process communication network where specialised subagents pass structured payloads over an event bus.

## 2. Dynamic Team Topology
```
                  ┌──────────────────┐
                  │ Director Agent   │
                  └────────┬─────────┘
                           │ Task Delegation
         ┌─────────────────┼─────────────────┐
         ▼                 ▼                 ▼
 ┌───────────────┐ ┌───────────────┐ ┌───────────────┐
 │ Researcher    │ │ Programmer    │ │ Reviewer      │
 │ (Gemini 2.5)  │ │ (Codex/Groq)  │ │ (Gemini/Llama)│
 └───────────────┘ └───────────────┘ └───────────────┘
```

## 3. Communication Protocol

### Event Payload: Task Delegation
```json
{
  "sender": "director",
  "recipient": "researcher",
  "message_id": "msg_90a1bc3e",
  "task": "Find all usages of secret-tool within director.py and model_pool.py",
  "context": {}
}
```

### Event Payload: Task Result Response
```json
{
  "sender": "researcher",
  "recipient": "programmer",
  "message_id": "msg_90a1bc3f",
  "reply_to": "msg_90a1bc3e",
  "status": "completed",
  "result_payload": {
    "files": ["director.py:L24", "model_pool.py:L26"],
    "analysis": "secret-tool is called via subprocess.run() to fetch keys"
  }
}
```

## 4. Python Async Queue Implementation

```python
import asyncio
from typing import Dict, List, Callable

class AgentNode:
    def __init__(self, name: str, message_bus: 'MessageBus'):
        self.name = name
        self.message_bus = message_bus
        self.queue = asyncio.Queue()
        self.message_bus.register(self)

    async def send(self, recipient: str, payload: dict):
        payload["sender"] = self.name
        payload["recipient"] = recipient
        await self.message_bus.route(payload)

    async def receive_loop(self, on_message: Callable[[dict], Any]):
        while True:
            msg = await self.queue.get()
            try:
                await on_message(msg)
            except Exception as e:
                print(f"[{self.name}] Error handling message: {e}")
            finally:
                self.queue.task_done()

class MessageBus:
    def __init__(self):
        self.nodes: Dict[str, AgentNode] = {}

    def register(self, node: AgentNode):
        self.nodes[node.name] = node

    async def route(self, payload: dict):
        recipient = payload.get("recipient")
        if recipient in self.nodes:
            await self.nodes[recipient].queue.put(payload)
        else:
            print(f"Routing error: Agent '{recipient}' not registered")
```

## 5. Verification & Acceptance Criteria
- [ ] Task routing between Researcher -> Programmer -> Reviewer operates without blocking main thread.
- [ ] Direct thread communications do not use standard shells, subprocesses, or WezTerm windows.
- [ ] Messages are fully logged, serialised, and match schemas under < 5ms latency.
