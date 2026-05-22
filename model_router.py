"""Task routing for the Boss System Director.

Uses the shared model pool and falls back to deterministic keyword routing if
the LLM is unavailable.
"""
from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any, TypedDict


DIRECTOR_DIR = Path(__file__).resolve().parent
LOG_FILE = DIRECTOR_DIR / "boss-system" / "logs" / "codex-build.log"

logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)
logger = logging.getLogger("model_router")


class RouteDecision(TypedDict):
    office: str
    model: str
    timeout: int
    mode: str
    flags: list[str]
    reason: str


OFFICES = {"codex", "agy", "opencode", "director", "crew"}


# Models each office's CLI actually accepts. The Gemini router sometimes invents
# model names (e.g. "shell-executor"); _valid_model() replaces anything not
# recognized here with a safe per-office default.
OFFICE_DEFAULT_MODEL = {
    "codex": "gpt-5.5",
    "agy": "gemini-2.5-flash",
    "opencode": "",      # empty = let opencode use its own configured model
    "director": "none",
}
OFFICE_ALLOWED_MODELS = {
    "codex": {"gpt-5.5"},
    "agy": {"gemini-2.5-flash", "gemini-2.5-pro"},
    "director": {"none"},
}


def _valid_model(office: str, model: str) -> str:
    """Return model if the office accepts it, else the office's safe default."""
    if office == "opencode":
        # opencode needs provider/model form; a bare name is a hallucination.
        return model if "/" in model else OFFICE_DEFAULT_MODEL["opencode"]
    if model in OFFICE_ALLOWED_MODELS.get(office, set()):
        return model
    return OFFICE_DEFAULT_MODEL.get(office, "")


def _load_llm() -> Any:
    from model_pool import generate

    return generate


def _json_from_text(text: str) -> dict[str, Any]:
    cleaned = text.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.strip("`")
        if cleaned.lower().startswith("json"):
            cleaned = cleaned[4:].strip()
    start = cleaned.find("{")
    end = cleaned.rfind("}")
    if start >= 0 and end > start:
        cleaned = cleaned[start : end + 1]
    return json.loads(cleaned)


def _heuristic_route(task: str, reason: str = "heuristic fallback") -> RouteDecision:
    text = task.lower()

    if any(word in text for word in ("rm ", "delete", "deploy", "payment", "secret", "production")):
        return {
            "office": "codex",
            "model": "gpt-5.5",
            "timeout": 3600,
            "mode": "careful",
            "flags": ["high_attention"],
            "reason": reason,
        }
    if any(word in text for word in ("architecture", "research", "analyze", "compare", "investigate")):
        return {
            "office": "agy",
            "model": "gemini-2.5-flash",
            "timeout": 1800,
            "mode": "analysis",
            "flags": [],
            "reason": reason,
        }
    if any(word in text for word in ("echo", "date", "pwd", "ls ", "status")):
        return {
            "office": "director",
            "model": "none",
            "timeout": 120,
            "mode": "direct",
            "flags": [],
            "reason": reason,
        }
    if any(word in text for word in ("quick", "small", "simple", "format", "typo")):
        return {
            "office": "opencode",
            "model": "",
            "timeout": 900,
            "mode": "fast",
            "flags": [],
            "reason": reason,
        }
    return {
        "office": "codex",
        "model": "gpt-5.5",
        "timeout": 3600,
        "mode": "coding",
        "flags": [],
        "reason": reason,
    }


_SAFE_SHELL_CMDS = {
    "echo", "pwd", "ls", "date", "whoami", "cat", "head", "tail", "wc", "df", "uptime",
}


def _shell_shortcut(task: str) -> RouteDecision | None:
    """Route trivial, safe shell commands straight to the director — no LLM call.

    The Gemini router sometimes hallucinates an office/model for commands as
    simple as 'echo hello' (e.g. opencode + a non-existent model), which then
    fails to spawn. A first-token check keeps these deterministic and free.
    """
    parts = task.strip().split()
    if parts and parts[0] in _SAFE_SHELL_CMDS:
        return {
            "office": "director",
            "model": "none",
            "timeout": 120,
            "mode": "direct",
            "flags": [],
            "reason": "deterministic shell shortcut",
        }
    return None


def _normalize_route(raw: dict[str, Any], task: str) -> RouteDecision:
    fallback = _heuristic_route(task)
    office = str(raw.get("office") or fallback["office"]).lower()
    if office not in OFFICES:
        office = fallback["office"]

    # The director runs shell directly and ignores any model; never let a
    # hallucinated model name leak into the mission file or office spawn.
    if office == "director":
        return {
            "office": "director",
            "model": "none",
            "timeout": fallback["timeout"],
            "mode": str(raw.get("mode") or fallback["mode"]),
            "flags": [],
            "reason": str(raw.get("reason") or fallback["reason"]),
        }

    flags = raw.get("flags", fallback["flags"])
    if not isinstance(flags, list):
        flags = [str(flags)]

    timeout = raw.get("timeout", fallback["timeout"])
    try:
        timeout_int = int(timeout)
    except (TypeError, ValueError):
        timeout_int = fallback["timeout"]

    return {
        "office": office,
        "model": _valid_model(office, str(raw.get("model") or fallback["model"])),
        "timeout": timeout_int,
        "mode": str(raw.get("mode") or fallback["mode"]),
        "flags": [str(flag) for flag in flags],
        "reason": str(raw.get("reason") or fallback["reason"]),
    }


def classify_task(task: str) -> RouteDecision:
    """Classify a task into an office/model/mode decision."""
    shortcut = _shell_shortcut(task)
    if shortcut is not None:
        logger.info("classified task office=director model=none (shell shortcut)")
        return shortcut

    prompt = f"""
Return only valid JSON for routing this task.

Allowed offices:
- codex: complex coding, risky changes, critical work
- agy: deep research, architecture, analysis, content/writing
- opencode: quick lightweight implementation or shell tasks
- director: simple shell commands or coordination only

JSON schema:
{{"office":"codex|agy|opencode|director","model":"string","timeout":seconds,"mode":"string","flags":["string"],"reason":"short reason"}}

Task:
{task}
"""
    try:
        generate = _load_llm()
        response = generate(prompt, system="You are a strict JSON-only task router.")
        raw = _json_from_text(response)
        decision = _normalize_route(raw, task)
        logger.info("classified task office=%s model=%s", decision["office"], decision["model"])
        return decision
    except Exception as exc:
        logger.exception("LLM routing failed; using heuristic route: %s", exc)
        return _heuristic_route(task, f"LLM routing failed: {exc}")


def route_task(task: str) -> RouteDecision:
    """Compatibility alias for callers that expect route_task."""
    return classify_task(task)
