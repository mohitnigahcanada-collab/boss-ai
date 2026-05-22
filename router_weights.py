"""Routing weights — makes routing smarter using historical success rates."""
from model_router import classify_task, RouteDecision
from lesson_store import success_rate


def adjusted_route(task: str) -> RouteDecision:
    """Route a task, adjusting the office based on lesson_store success rates."""
    decision = classify_task(task)
    office = decision["office"]
    rate = success_rate(office)

    if office == "opencode" and rate is not None and rate < 0.3:
        decision["office"] = "director"
        decision["model"] = "none"
        decision["reason"] += " [downgraded: low opencode success rate]"
    if office == "agy" and rate is not None and rate < 0.3:
        decision["office"] = "opencode"
        decision["model"] = ""
        decision["reason"] += " [downgraded: low agy success rate]"
    if office == "codex" and rate is not None and rate < 0.3:
        decision["office"] = "opencode"
        decision["model"] = ""
        decision["reason"] += " [downgraded: low codex success rate]"

    return decision


def get_routing_report() -> str:
    """Return a text report of routing weights per office."""
    lines = ["Routing weights:"]
    for office in ["director", "opencode", "agy", "codex"]:
        rate = success_rate(office)
        label = f"{rate:.0%}" if rate is not None else "no data"
        lines.append(f"  {office:<10} {label}")
    return "\n".join(lines)
