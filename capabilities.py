"""Capabilities registry — imports core modules and exposes health status."""
from __future__ import annotations

import logging
from typing import Any

from builderbrain_client import BuilderBrainClient
from office_spawner import OFFICE_LOGS

logger = logging.getLogger("capabilities")


def health() -> dict[str, Any]:
    """Return a dict of each capability's status."""
    status: dict[str, Any] = {}

    # BuilderBrain health
    try:
        client = BuilderBrainClient()
        result = client.status()
        status["builderbrain"] = {
            "healthy": result.get("ok", False) or result.get("status") == "ok",
            "details": result,
        }
    except Exception as exc:
        logger.warning("BuilderBrain health check failed: %s", exc)
        status["builderbrain"] = {"healthy": False, "error": str(exc)}

    # Office spawner health — check that log paths are accessible
    try:
        office_status = {}
        for name, log_path in OFFICE_LOGS.items():
            office_status[name] = {
                "log_exists": log_path.exists(),
                "log_path": str(log_path),
            }
        status["office_spawner"] = {
            "healthy": True,
            "offices": office_status,
        }
    except Exception as exc:
        logger.warning("Office spawner health check failed: %s", exc)
        status["office_spawner"] = {"healthy": False, "error": str(exc)}

    return status
