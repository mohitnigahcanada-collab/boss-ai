"""Research Panel: collects BuilderBrain context and optionally Brave research."""
from pathlib import Path
from builderbrain_client import get_context


def needs_live_research(task: str) -> bool:
    keywords = ["current", "latest", "weather", "news", "price", "stock", "2024", "2025", "2026"]
    task_lower = task.lower()
    return any(kw in task_lower for kw in keywords)


def collect_research(task: str, mission_path: Path) -> dict:
    research_path = mission_path / "research.md"

    bb_status = "unavailable"
    bb_version = "unknown"
    context_available = False
    context_result = {"available": False}

    try:
        import json
        import urllib.request
        r = urllib.request.urlopen("http://127.0.0.1:8765/status", timeout=5)
        result = json.loads(r.read())
        bb_status = "available"
        bb_version = result.get("version", "unknown")
    except Exception as e:
        bb_status = f"unavailable: {e}"

    try:
        context_result = get_context(task)
        context_available = context_result.get("available", False)
    except Exception:
        context_available = False

    content_parts = [
        "# Research\n",
        "## BuilderBrain\n",
        f"Status: {bb_status}\n",
        f"Version: {bb_version}\n",
        f"Context available: {context_available}\n",
    ]

    if context_available:
        import json as _json
        content_parts.append(
            "\n## Context\n\n```json\n"
            + _json.dumps(context_result, indent=2)[:2000]
            + "\n```\n"
        )

    needs_live = needs_live_research(task)
    if needs_live:
        content_parts.append(
            "\n## Live Research\n\nThis task may need current data. "
            "Brave/web research was flagged but not executed (requires key).\n"
        )
    else:
        content_parts.append("\n## Live Research\n\nNot needed for this task.\n")

    research_path.write_text("".join(content_parts))

    return {
        "builderbrain_available": bb_status,
        "context_available": context_available,
        "needs_live_research": needs_live,
    }
