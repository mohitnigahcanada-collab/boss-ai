"""Mission Board: local JSON state machine for serious tasks."""
import json
from datetime import datetime, timezone
from pathlib import Path

DIRECTOR_DIR = Path(__file__).resolve().parent
BOARD_DIR = DIRECTOR_DIR / "boss-system" / "mission-board"

ALLOWED_STATES = [
    "new", "context_loaded", "researched", "specced",
    "design_review_passed", "building", "validating",
    "audit_passed", "audit_failed", "repairing", "done", "blocked",
]


def _ensure_board_dir():
    BOARD_DIR.mkdir(parents=True, exist_ok=True)


def create_board_item(mission_id: str, task: str) -> Path:
    _ensure_board_dir()
    now = datetime.now(timezone.utc).isoformat()
    state = {
        "mission_id": mission_id,
        "state": "new",
        "task": task,
        "created_at": now,
        "updated_at": now,
        "current_gate": "context",
        "blocking_reason": "",
    }
    path = BOARD_DIR / f"{mission_id}.json"
    path.write_text(json.dumps(state, indent=2))
    return path


def update_board_state(mission_id: str, state: str, **fields) -> None:
    path = BOARD_DIR / f"{mission_id}.json"
    if not path.exists():
        raise FileNotFoundError(f"No board state for mission {mission_id}")
    data = json.loads(path.read_text())
    data["state"] = state
    data["updated_at"] = datetime.now(timezone.utc).isoformat()
    data.update(fields)
    path.write_text(json.dumps(data, indent=2))


def load_board_state(mission_id: str) -> dict:
    path = BOARD_DIR / f"{mission_id}.json"
    if not path.exists():
        return {}
    return json.loads(path.read_text())
