# SOTA Specification: Telemetry, Observability & DAG Tracing

## 1. Objective
Establish an end-to-end observability pipeline to trace multi-agent DAG execution, record individual node performance, monitor token metrics (input/output counts, costs), and capture detailed telemetry for prompt engineering and debugging.

## 2. Technical Architecture
```mermaid
graph TD
    A[Agent Invocation] -->|Start Span| B[OpenTelemetry Tracer]
    B -->|Execute Step| C[Node Executor]
    C -->|API LLM Request| D[LLM Call]
    D -->|Token & Time Stats| E[Instrumentation Hook]
    E -->|Publish Metrics| F[(Telemetry Store / Jaeger / OTLP)]
    C -->|End Span| B
```

## 3. Telemetry Payload & Database Schema

### Table: `telemetry_spans`
Stores trace and span structures conforming to OpenTelemetry specifications.
```sql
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
    attributes JSONB NOT NULL
);
```

### Table: `llm_cost_metrics`
Logs precise LLM token usage and calculates operational cost profiles.
```sql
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
);
```

## 4. API & Interface Protocol

### Tracing Context Manager
Interface for managing distributed traces across individual agent node steps:

```python
from abc import ABC, abstractmethod
from typing import Any, Dict, Optional
import time

class BaseTracer(ABC):
    @abstractmethod
    def start_span(self, name: str, trace_id: str, parent_span_id: Optional[str] = None, attributes: Optional[Dict[str, Any]] = None) -> str:
        """Starts a span for a node execution block and returns a span_id."""
        pass

    @abstractmethod
    def end_span(self, span_id: str, status_code: str, error_message: Optional[str] = None) -> None:
        """Closes the span and persists metrics to the instrumentation engine."""
        pass

    @abstractmethod
    def record_llm_call(self, span_id: str, model: str, input_tokens: int, output_tokens: int, latency_ms: int) -> None:
        """Explicitly records input/output token usage and maps to dynamic pricing structures."""
        pass
```

### Trace Span Attributes Envelope
Attributes payload structure logged in the `attributes` JSON field:
```json
{
  "agent.role": "CodeWriter",
  "system.os": "linux",
  "llm.temperature": 0.2,
  "node.input.keys": ["codebase_path", "test_file"],
  "node.output.keys": ["patch_diff", "linter_success"],
  "process.pid": 32849
}
```

## 5. Verification & Acceptance Criteria
- [ ] Visualizable DAG graph reconstruction is possible purely from querying `telemetry_spans` for any given `trace_id`.
- [ ] System overhead for tracing and payload generation adds less than 3% latency to standard agent run loops.
- [ ] Supports hot-swappable exporters (OTLP over gRPC/HTTP, Local JSON Log, or SQLite).
