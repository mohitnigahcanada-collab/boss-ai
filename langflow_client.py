"""Small REST client for LangFlow."""
from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

import requests


DIRECTOR_DIR = Path(__file__).resolve().parent
LOG_FILE = DIRECTOR_DIR / "boss-system" / "logs" / "codex-build.log"
BASE_URL = "http://localhost:7860"

logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)
logger = logging.getLogger("langflow_client")


class LangFlowClient:
    def __init__(self, base_url: str = BASE_URL, timeout: int = 120) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    def run_flow(self, flow_id: str, inputs: dict[str, Any]) -> dict[str, Any]:
        payload = {"input_value": inputs, "inputs": inputs}
        errors: list[str] = []
        for path in (f"/api/v1/run/{flow_id}", f"/v1/run/{flow_id}"):
            url = f"{self.base_url}{path}"
            try:
                response = requests.post(url, json=payload, timeout=self.timeout)
                if response.status_code < 400:
                    return response.json() if response.content else {"ok": True}
                errors.append(f"{path}: HTTP {response.status_code} {response.text[:200]}")
            except Exception as exc:
                errors.append(f"{path}: {exc}")
        raise RuntimeError("; ".join(errors))


_client = LangFlowClient()


def run_flow(flow_id: str, inputs: dict[str, Any]) -> dict[str, Any]:
    return _client.run_flow(flow_id, inputs)

