"""Checkpointer module for SOTA‑1 – Graph State Persistence.
Implements a SQLite‑backed checkpoint store that satisfies the
`BaseCheckpointer` abstract interface defined in the SOTA‑1 spec.
All writes are atomic and the module exposes a singleton `checkpointer`
instance for easy import from other parts of the system.
"""

import json
import sqlite3
import uuid
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any, Dict, List, Optional

# ---------------------------------------------------------------------------
# Abstract contract – matches the specification in `sota/1_graph_state_persistence.md`
# ---------------------------------------------------------------------------

class BaseCheckpointer(ABC):
    @abstractmethod
    def get(self, session_id: str, checkpoint_id: Optional[str] = None) -> Optional[Dict[str, Any]]:
        """Retrieve the exact state payload for a given session and checkpoint.
        If ``checkpoint_id`` is ``None`` the latest checkpoint for the session is returned.
        """
        pass

    @abstractmethod
    def save(
        self,
        session_id: str,
        node_name: str,
        state: Dict[str, Any],
        parent_id: Optional[str] = None,
    ) -> str:
        """Serialize and persist the state payload. Returns the generated ``checkpoint_id``.
        """
        pass

    @abstractmethod
    def list_history(self, session_id: str) -> List[Dict[str, Any]]:
        """Return a chronological list of checkpoint metadata for ``session_id``.
        Each entry contains ``checkpoint_id``, ``timestamp`` and ``node_name``.
        """
        pass

# ---------------------------------------------------------------------------
# Concrete SQLite implementation
# ---------------------------------------------------------------------------

class SqliteCheckpointer(BaseCheckpointer):
    def __init__(self, db_path: Path):
        self.db_path = db_path.expanduser().resolve()
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(self.db_path, check_same_thread=False, timeout=30.0)
        self.conn.execute("PRAGMA foreign_keys = ON")
        self.conn.execute("PRAGMA journal_mode = WAL")
        self.conn.execute("PRAGMA busy_timeout = 30000")
        self._ensure_schema()

    def _ensure_schema(self) -> None:
        cursor = self.conn.cursor()
        # Table for individual checkpoints
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS checkpoints (
                session_id TEXT NOT NULL,
                checkpoint_id TEXT NOT NULL,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                parent_checkpoint_id TEXT,
                state_payload JSON NOT NULL,
                node_name TEXT NOT NULL,
                PRIMARY KEY (session_id, checkpoint_id)
            )
            """
        )
        # Table for session level metadata (future‑proof)
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS session_metadata (
                session_id TEXT PRIMARY KEY,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                status TEXT CHECK(status IN ('active','paused','completed','failed')),
                config JSON
            )
            """
        )
        self.conn.commit()

    def save(
        self,
        session_id: str,
        node_name: str,
        state: Dict[str, Any],
        parent_id: Optional[str] = None,
    ) -> str:
        checkpoint_id = str(uuid.uuid4())
        payload = json.dumps(state, ensure_ascii=False)
        self.conn.execute(
            "INSERT INTO checkpoints (session_id, checkpoint_id, parent_checkpoint_id, state_payload, node_name) "
            "VALUES (?, ?, ?, ?, ?)",
            (session_id, checkpoint_id, parent_id, payload, node_name),
        )
        self.conn.commit()
        return checkpoint_id

    def get(self, session_id: str, checkpoint_id: Optional[str] = None) -> Optional[Dict[str, Any]]:
        cursor = self.conn.cursor()
        if checkpoint_id is None:
            # Latest checkpoint for the session – order by timestamp desc
            cursor.execute(
                "SELECT state_payload FROM checkpoints "
                "WHERE session_id = ? ORDER BY timestamp DESC LIMIT 1",
                (session_id,),
            )
        else:
            cursor.execute(
                "SELECT state_payload FROM checkpoints "
                "WHERE session_id = ? AND checkpoint_id = ?",
                (session_id, checkpoint_id),
            )
        row = cursor.fetchone()
        if not row:
            return None
        return json.loads(row[0])

    def list_history(self, session_id: str) -> List[Dict[str, Any]]:
        cursor = self.conn.cursor()
        cursor.execute(
            "SELECT checkpoint_id, timestamp, node_name FROM checkpoints "
            "WHERE session_id = ? ORDER BY timestamp ASC",
            (session_id,),
        )
        rows = cursor.fetchall()
        return [
            {"checkpoint_id": cid, "timestamp": ts, "node_name": name}
            for cid, ts, name in rows
        ]

# ---------------------------------------------------------------
# Global singleton used throughout the codebase
# ---------------------------------------------------------------

def _default_db_path() -> Path:
    # ``boss-system/state.db`` lives alongside the other system data
    return Path(__file__).resolve().parent / "boss-system" / "state.db"

checkpointer = SqliteCheckpointer(_default_db_path())

# ---------------------------------------------------------------------------
# Simple self‑test when the module is executed directly
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    # Create a demo session
    demo_session = "demo-session"
    demo_state = {"example": 123, "message": "hello"}
    cp_id = checkpointer.save(demo_session, "demo_node", demo_state)
    retrieved = checkpointer.get(demo_session, cp_id)
    print("PASS" if retrieved == demo_state else "FAIL")
