"""Provider Scores
Write full scores schema and append JSONL learning records.
Upgraded from minimal 4-field write to full 14-field schema + JSONL.
"""
import json
from datetime import datetime, timezone
from pathlib import Path

DIRECTOR_DIR = Path(__file__).resolve().parent
SCORES_DIR = DIRECTOR_DIR / "boss-system" / "lessons"


def write_scores(mission_path: Path, data: dict) -> None:
    scores_file = mission_path / "scores.json"

    if scores_file.is_file():
        try:
            existing = json.loads(scores_file.read_text())
        except Exception:
            existing = {}
    else:
        existing = {}

    full = {
        "mission_id": existing.get("mission_id", data.get("mission_id", "")),
        "task_type": existing.get("task_type", data.get("task_type", "unknown")),
        "executor": existing.get("executor", data.get("executor", "opencode")),
        "reviewers": existing.get("reviewers", data.get("reviewers", [])),
        "builderbrain_used": existing.get("builderbrain_used", data.get("builderbrain_used", False)),
        "brave_used": existing.get("brave_used", data.get("brave_used", False)),
        "design_review": existing.get("design_review", data.get("design_review", "uncertain")),
        "validation": existing.get("validation", data.get("validation", "uncertain")),
        "audit": existing.get("audit", data.get("audit", "uncertain")),
        "final_judgment": existing.get("final_judgment", data.get("final_judgment", "uncertain")),
        "retry_used": existing.get("retry_used", data.get("retry_used", False)),
        "issues_found": existing.get("issues_found", data.get("issues_found", 0)),
        "useful_reviewers": existing.get("useful_reviewers", data.get("useful_reviewers", [])),
        "future_hint": existing.get("future_hint", data.get("future_hint", "")),
    }
    full.update(data)

    scores_file.write_text(json.dumps(full, indent=2))
    append_provider_score(full)


def append_provider_score(data: dict) -> None:
    SCORES_DIR.mkdir(parents=True, exist_ok=True)
    log_file = SCORES_DIR / "provider_scores.jsonl"

    record = {
        "mission_id": data.get("mission_id", ""),
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "final_judgment": data.get("final_judgment", "uncertain"),
        "retry_used": data.get("retry_used", False),
        "issues_found": data.get("issues_found", 0),
        "future_hint": data.get("future_hint", ""),
    }

    with log_file.open("a") as f:
        f.write(json.dumps(record) + "\n")
