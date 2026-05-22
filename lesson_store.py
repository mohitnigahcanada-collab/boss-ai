"""Lesson store — persistent JSONL lesson database."""
import json
import datetime
from pathlib import Path

DIRECTOR_DIR = Path(__file__).resolve().parent
LESSONS_FILE = DIRECTOR_DIR / "boss-system" / "lessons" / "lessons.jsonl"


def save(
    task: str,
    office: str,
    model: str,
    success: bool,
    elapsed_secs: float,
    result_preview: str = "",
) -> None:
    """Append one lesson record to the JSONL file."""
    LESSONS_FILE.parent.mkdir(parents=True, exist_ok=True)
    record = {
        "ts": datetime.datetime.now().isoformat(timespec="seconds"),
        "task": task,
        "office": office,
        "model": model,
        "success": bool(success),
        "elapsed": float(elapsed_secs),
        "result_preview": str(result_preview)[:200],
    }
    with LESSONS_FILE.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record) + "\n")


def get_all() -> list[dict]:
    """Return all lesson records."""
    if not LESSONS_FILE.exists():
        return []
    entries = []
    for line in LESSONS_FILE.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        try:
            entries.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    return entries


def success_rate(office: str) -> float | None:
    """Return success rate for an office, or None if no data."""
    entries = [l for l in get_all() if l.get("office") == office]
    if not entries:
        return None
    return sum(1 for l in entries if l.get("success")) / len(entries)


def summary() -> dict:
    """Return summary of all lessons grouped by office."""
    all_lessons = get_all()
    offices = set(l.get("office", "?") for l in all_lessons)
    by_office = {}
    for office in offices:
        entries = [l for l in all_lessons if l.get("office") == office]
        rate = success_rate(office)
        by_office[office] = {"total": len(entries), "success_rate": rate}
    return {"total": len(all_lessons), "by_office": by_office}
