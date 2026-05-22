"""Session persistence for the Boss System."""
from __future__ import annotations

import json
import datetime
from pathlib import Path
from typing import Any

DIRECTOR_DIR = Path(__file__).resolve().parent
SESSION_DIR = DIRECTOR_DIR / "boss-system" / "sessions"
SESSION_DIR.mkdir(parents=True, exist_ok=True)

CURRENT_SESSION = SESSION_DIR / "current.json"
HISTORY_FILE = SESSION_DIR / "history.jsonl"


def save_session(state: dict[str, Any], goal: str) -> dict[str, Any]:
    """Save the current run state to disk and append to history."""
    record = {
        "ts": datetime.datetime.now().isoformat(timespec="seconds"),
        "goal": goal,
        "office": state.get("office", ""),
        "model": state.get("model", ""),
        "risk": state.get("risk", ""),
        "approved": state.get("approved", False),
        "result": state.get("result", ""),
    }
    CURRENT_SESSION.write_text(json.dumps(record, indent=2), encoding="utf-8")
    with HISTORY_FILE.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record) + "\n")
    return record


def load_last() -> dict[str, Any] | None:
    """Load the most recent session record."""
    if not CURRENT_SESSION.exists():
        return None
    try:
        return json.loads(CURRENT_SESSION.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, ValueError):
        return None


def load_history(limit: int = 20) -> list[dict[str, Any]]:
    """Load recent session history, newest first."""
    if not HISTORY_FILE.exists():
        return []
    lines = HISTORY_FILE.read_text(encoding="utf-8").strip().splitlines()
    records = []
    for line in reversed(lines[-limit:]):
        try:
            records.append(json.loads(line))
        except (json.JSONDecodeError, ValueError):
            continue
    return records
