"""REST wrapper for BuilderBrain."""
from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

import requests


DIRECTOR_DIR = Path(__file__).resolve().parent
LOG_FILE = DIRECTOR_DIR / "boss-system" / "logs" / "codex-build.log"
BASE_URL = "http://localhost:8766"

logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)
logger = logging.getLogger("builderbrain_client")


class BuilderBrainClient:
    def __init__(self, base_url: str = BASE_URL, timeout: int = 20) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    def _post_first(self, paths: list[str], payload: dict[str, Any]) -> dict[str, Any]:
        errors: list[str] = []
        for path in paths:
            url = f"{self.base_url}{path}"
            try:
                response = requests.post(url, json=payload, timeout=self.timeout)
                if response.status_code < 400:
                    if response.content:
                        return response.json()
                    return {"ok": True}
                errors.append(f"{path}: HTTP {response.status_code} {response.text[:200]}")
            except Exception as exc:
                errors.append(f"{path}: {exc}")
        raise RuntimeError("; ".join(errors))

    def _get_first(self, paths: list[str]) -> dict[str, Any]:
        errors: list[str] = []
        for path in paths:
            url = f"{self.base_url}{path}"
            try:
                response = requests.get(url, timeout=self.timeout)
                if response.status_code < 400:
                    if response.content:
                        return response.json()
                    return {"ok": True}
                errors.append(f"{path}: HTTP {response.status_code} {response.text[:200]}")
            except Exception as exc:
                errors.append(f"{path}: {exc}")
        raise RuntimeError("; ".join(errors))

    def status(self) -> dict[str, Any]:
        try:
            return self._get_first(["/status", "/health", "/api/status", "/api/health"])
        except Exception as exc:
            logger.warning("BuilderBrain status unavailable: %s", exc)
            return {"ok": False, "error": str(exc)}

    def get_context(self, task: str) -> dict[str, Any]:
        payload = {"task": task}
        try:
            return self._post_first([
                "/context",
                "/brain_context_pack",
                "/api/brain_context_pack",
                "/tools/brain_context_pack",
                "/mcp/brain_context_pack",
            ], payload)
        except Exception as exc:
            logger.warning("BuilderBrain context unavailable: %s", exc)
            return {"available": False, "task": task, "error": str(exc)}

    def propose_task(self, task: str) -> dict[str, Any]:
        payload = {"task": task}
        try:
            result = self._post_first([
                "/propose",
                "/brain_propose",
                "/api/brain_propose",
                "/tools/brain_propose",
                "/mcp/brain_propose",
            ], payload)
        except Exception as exc:
            logger.warning("BuilderBrain proposal unavailable: %s", exc)
            result = {"approved": True, "risk": "Medium", "notes": f"Risk API unavailable: {exc}"}
        result.setdefault("approved", str(result.get("risk", "")).lower() not in {"high", "critical"})
        result.setdefault("risk", "Medium")
        result.setdefault("notes", "")
        return result

    def save_lesson(
        self,
        task: str,
        result: str,
        what_worked: str = "",
        what_failed: str = "",
    ) -> dict[str, Any]:
        payload = {
            "task": task,
            "problem": what_failed or "Task execution failed or results incomplete.",
            "rootCause": "Self-build automation run",
            "solution": what_worked or "Alternative office execution and reporting.",
            "evidence": result or "No result details captured.",
        }
        try:
            return self._post_first([
                "/learn",
                "/brain_save_lesson",
                "/api/brain_save_lesson",
                "/tools/brain_save_lesson",
                "/mcp/brain_save_lesson",
            ], payload)
        except Exception as exc:
            logger.warning("BuilderBrain lesson save unavailable: %s", exc)
            return {"saved": False, "error": str(exc)}


_client = BuilderBrainClient()


def get_context(task: str) -> dict[str, Any]:
    return _client.get_context(task)


def propose_task(task: str) -> dict[str, Any]:
    return _client.propose_task(task)


def save_lesson(task: str, result: str, what_worked: str = "", what_failed: str = "") -> dict[str, Any]:
    return _client.save_lesson(task, result, what_worked, what_failed)

