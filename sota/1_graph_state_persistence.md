# SOTA Specification: Graph State Persistence & Thread Isolation

## 1. Objective
Define a strict, SQLite/Postgres-backed state checkpointer to achieve thread-isolated persistence, multi-session capability, and exact state replay in the Boss System.

## 2. Technical Architecture
```mermaid
graph TD
    A[User Request] -->|Session ID| B[Director Node]
    B -->|Fetch State| C[(Database Checkpointer)]
    C -->|Current State| B
    B -->|Execute Step| D[Node Computation]
    D -->|Save Checkpoint| C
```

## 3. Database Schema Specification

### Table: `checkpoints`
Stores the complete state serialization at every node transition.
```sql
CREATE TABLE IF NOT EXISTS checkpoints (
    session_id TEXT NOT NULL,
    checkpoint_id TEXT NOT NULL,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    parent_checkpoint_id TEXT,
    state_payload JSONB NOT NULL,
    node_name TEXT NOT NULL,
    PRIMARY KEY (session_id, checkpoint_id)
);
```

### Table: `session_metadata`
Binds user sessions with specific configuration and parameters.
```sql
CREATE TABLE IF NOT EXISTS session_metadata (
    session_id TEXT PRIMARY KEY,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status TEXT CHECK(status IN ('active', 'paused', 'completed', 'failed')),
    config JSONB
);
```

## 4. API & Interface Protocol

### State Checkpoint Interface
Every checkpointer must implement the following abstract class in Python:

```python
from abc import ABC, abstractmethod
from typing import Any, Dict, Optional

class BaseCheckpointer(ABC):
    @abstractmethod
    def get(self, session_id: str, checkpoint_id: Optional[str] = None) -> Optional[Dict[str, Any]]:
        """Retrieve the exact state payload for a given session and checkpoint.
        If checkpoint_id is None, return the latest checkpoint.
        """
        pass

    @abstractmethod
    def save(self, session_id: str, node_name: str, state: Dict[str, Any], parent_id: Optional[str] = None) -> str:
        """Serialize and persist the state payload. Returns the newly generated checkpoint_id."""
        pass

    @abstractmethod
    def list_history(self, session_id: str) -> list[Dict[str, Any]]:
        """Return a chronological sequence of checkpoint metadata for state replay."""
        pass
```

## 5. Verification & Acceptance Criteria
- [ ] Concurrent sessions with identical thread IDs must have zero state leakage.
- [ ] Saving a checkpoint takes < 15ms locally.
- [ ] Replaying a past checkpoint perfectly restores the exact state payload dictionary.
