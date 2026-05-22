#!/home/mohit/langgraph-env/bin/python
"""Boss System Health Check — one-command status for all services."""
import sys
import threading
import urllib.request
import json
from pathlib import Path

DIRECTOR_DIR = Path(__file__).resolve().parent
LOG_DIR = DIRECTOR_DIR / "boss-system" / "logs"

_results = []
_critical_ok = 0
_critical_total = 0
_noncritical_ok = 0
_noncritical_total = 0


def _check(name: str, critical: bool, fn):
    global _critical_ok, _critical_total, _noncritical_ok, _noncritical_total
    try:
        detail = fn()
        status = "OK  "
        if critical:
            _critical_ok += 1
        else:
            _noncritical_ok += 1
    except Exception as exc:
        status = "FAIL"
        detail = str(exc)
        if not critical:
            status = "SKIP"
            detail += " (non-critical)"
    if critical:
        _critical_total += 1
    else:
        _noncritical_total += 1
    _results.append((status, name, detail))


def _check_director():
    from director import run
    state = run("echo healthcheck")
    result = state.get("result", "")
    if "healthcheck" in result:
        return "run() returned 'healthcheck'"
    raise RuntimeError(f"Unexpected result: {result[:80]}")


def _check_model_pool():
    result_holder = {"value": None, "error": None}

    def _run():
        try:
            import model_pool
            r = model_pool.generate("say OK", system="Reply with just: OK")
            result_holder["value"] = r
        except Exception as exc:
            result_holder["error"] = str(exc)

    t = threading.Thread(target=_run, daemon=True)
    t.start()
    t.join(timeout=15)
    if t.is_alive():
        raise RuntimeError("model_pool timed out after 15s")
    if result_holder["error"]:
        raise RuntimeError(result_holder["error"])
    if not result_holder["value"]:
        raise RuntimeError("Empty response")
    return f"generated {len(result_holder['value'])} chars"


def _check_builderbrain():
    r = urllib.request.urlopen("http://127.0.0.1:8766/status", timeout=3)
    data = json.loads(r.read())
    return f"v{data.get('version','?')}, {data.get('books',0)} books"


def _check_dashboard():
    r = urllib.request.urlopen("http://localhost:9000/api/status", timeout=3)
    data = json.loads(r.read())
    return f"tasks_done={data.get('tasks_done',0)}, pending={data.get('tasks_pending',0)}"


def _check_langflow():
    r = urllib.request.urlopen("http://localhost:7860", timeout=3)
    return f"HTTP {r.status}"


def _check_model_pool_log():
    log = LOG_DIR / "model_pool.log"
    if not log.exists():
        raise RuntimeError("log file missing")
    size = log.stat().st_size
    if size == 0:
        raise RuntimeError("log file empty")
    return f"{size} bytes"


def main():
    print("=== Boss System Health Check ===\n")

    _check("director_kernel", True, _check_director)
    _check("model_pool", True, _check_model_pool)
    _check("builderbrain", False, _check_builderbrain)
    _check("dashboard", False, _check_dashboard)
    _check("langflow", False, _check_langflow)
    _check("model_pool_log", False, _check_model_pool_log)

    for status, name, detail in _results:
        print(f"  [{status}] {name:<20} — {detail}")

    print(f"\nCritical: {_critical_ok}/{_critical_total} OK")
    print(f"Non-critical: {_noncritical_ok}/{_noncritical_total} OK")

    if _critical_ok < _critical_total:
        sys.exit(1)


if __name__ == "__main__":
    main()
