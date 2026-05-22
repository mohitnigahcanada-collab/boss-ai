"""Telemetry & observability (SOTA‑6).
Provides a SQLite‑backed tracer that stores spans and LLM cost metrics
as defined in `sota/6_telemetry_observability.md`.
"""

import uuid
import json
import time
from pathlib import Path
from typing import Any, Dict, Optional
import sqlite3

# ---------------------------------------------------------------------
# BaseTracer interface – matches the spec
# ---------------------------------------------------------------------

class BaseTracer:
    def start_span(self, name: str, trace_id: str, parent_span_id: Optional[str] = None, attributes: Optional[Dict[str, Any]] = None) -> str:
        raise NotImplementedError

    def end_span(self, span_id: str, status_code: str, error_message: Optional[str] = None) -> None:
        raise NotImplementedError

    def record_llm_call(self, span_id: str, model: str, input_tokens: int, output_tokens: int, latency_ms: int) -> None:
        raise NotImplementedError

# ---------------------------------------------------------------------
# SQLite implementation
# ---------------------------------------------------------------------

class SqliteTracer(BaseTracer):
    def __init__(self, db_path: Path | None = None):
        # Re‑use the same DB used for checkpoints – it lives under boss-system
        self.db_path = db_path or (Path(__file__).resolve().parent / "boss-system" / "state.db")
        self.conn = sqlite3.connect(
            self.db_path,
            detect_types=sqlite3.PARSE_DECLTYPES,
            check_same_thread=False,
            timeout=30.0,
        )
        self.conn.execute("PRAGMA foreign_keys = ON")
        self.conn.execute("PRAGMA journal_mode = WAL")
        self._ensure_schema()

    def _ensure_schema(self) -> None:
        cur = self.conn.cursor()
        # telemetry_spans table (already created by SOTA‑1, but ensure columns)
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS telemetry_spans (
                span_id TEXT PRIMARY KEY,
                trace_id TEXT NOT NULL,
                parent_span_id TEXT,
                session_id TEXT NOT NULL,
                node_name TEXT NOT NULL,
                start_time TIMESTAMP NOT NULL,
                end_time TIMESTAMP,
                status_code TEXT NOT NULL CHECK(status_code IN ('OK', 'ERROR', 'UNSET')),
                status_message TEXT,
                attributes JSON NOT NULL
            )
            """
        )
        # llm_cost_metrics table
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS llm_cost_metrics (
                metric_id TEXT PRIMARY KEY,
                span_id TEXT NOT NULL,
                model_name TEXT NOT NULL,
                input_tokens INTEGER NOT NULL,
                output_tokens INTEGER NOT NULL,
                input_cost_usd REAL NOT NULL,
                output_cost_usd REAL NOT NULL,
                latency_ms INTEGER NOT NULL,
                FOREIGN KEY(span_id) REFERENCES telemetry_spans(span_id)
            )
            """
        )
        self.conn.commit()

    # -----------------------------------------------------------------
    def start_span(self, name: str, trace_id: str, parent_span_id: Optional[str] = None, attributes: Optional[Dict[str, Any]] = None) -> str:
        span_id = str(uuid.uuid4())
        session_id = trace_id  # For simplicity we reuse trace_id as session_id
        start_ts = time.time()
        attrs_json = json.dumps(attributes or {})
        self.conn.execute(
            "INSERT INTO telemetry_spans (span_id, trace_id, parent_span_id, session_id, node_name, start_time, status_code, attributes) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (span_id, trace_id, parent_span_id, session_id, name, start_ts, "UNSET", attrs_json),
        )
        self.conn.commit()
        return span_id

    def end_span(self, span_id: str, status_code: str, error_message: Optional[str] = None) -> None:
        end_ts = time.time()
        self.conn.execute(
            "UPDATE telemetry_spans SET end_time = ?, status_code = ?, status_message = ? WHERE span_id = ?",
            (end_ts, status_code, error_message, span_id),
        )
        self.conn.commit()

    def record_llm_call(self, span_id: str, model: str, input_tokens: int, output_tokens: int, latency_ms: int) -> None:
        metric_id = str(uuid.uuid4())
        # Simple USD pricing map (hard‑coded per spec)
        price_map = {
            "groq": 0.0001,
            "gemini-flash": 0.00015,
            "gpt-4o": 0.005,
            "mistral-large": 0.003,
        }
        unit_price = price_map.get(model.lower(), 0.0001)
        input_cost = input_tokens * unit_price
        output_cost = output_tokens * unit_price
        self.conn.execute(
            "INSERT INTO llm_cost_metrics (metric_id, span_id, model_name, input_tokens, output_tokens, input_cost_usd, output_cost_usd, latency_ms) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (metric_id, span_id, model, input_tokens, output_tokens, input_cost, output_cost, latency_ms),
        )
        self.conn.commit()

# Global tracer instance
tracer = SqliteTracer()

# ---------------------------------------------------------------------
# Decorator for node functions (SOTA‑6)
# ---------------------------------------------------------------------

def trace_node(func):
    """Wrap a director node to emit a span around its execution.
    The function must accept a single ``state`` argument and return a new
    state dictionary. The wrapper adds a ``trace_id`` (derived from the
    session ID) and records success/failure.
    """

    def wrapper(state):
        # Determine trace identifier – use session_id if present, else a new UUID
        session_id = state.get("session_id") or str(uuid.uuid4())
        node_name = func.__name__
        # Begin span
        span_id = tracer.start_span(node_name, session_id, attributes={"node": node_name})
        try:
            new_state = func(state)
            tracer.end_span(span_id, "OK")
            # Merge span info back into state for downstream nodes if desired
            return new_state
        except Exception as exc:
            tracer.end_span(span_id, "ERROR", str(exc))
            raise

    return wrapper

# Simple CLI to view recent telemetry (optional)
if __name__ == "__main__":
    import sys
    db = tracer.conn
    cur = db.cursor()
    cur.execute("SELECT span_id, node_name, start_time, end_time, status_code FROM telemetry_spans ORDER BY start_time DESC LIMIT 10")
    rows = cur.fetchall()
    for r in rows:
        print(r)
