"""Boss System HTTP API — external triggers on port 8001."""
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import sys
from pathlib import Path

DIRECTOR_DIR = Path(__file__).resolve().parent


class BossAPIHandler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _send_json(self, code: int, data: dict) -> None:
        body = json.dumps(data, default=str).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _read_body(self) -> dict:
        length = int(self.headers.get("Content-Length", 0))
        if length == 0:
            return {}
        return json.loads(self.rfile.read(length))

    def do_GET(self) -> None:
        if self.path == "/health":
            self._send_json(200, {"ok": True})
        elif self.path == "/status":
            director_ready = False
            try:
                import director
                director_ready = True
            except Exception:
                pass
            self._send_json(200, {
                "service": "Boss System API",
                "port": 8001,
                "python": "~/langgraph-env/bin/python",
                "director_ready": director_ready,
            })
        elif self.path == "/lessons":
            try:
                import lesson_store
                self._send_json(200, lesson_store.summary())
            except Exception as exc:
                self._send_json(500, {"error": str(exc)})
        else:
            self._send_json(404, {"error": "not found"})

    def do_POST(self) -> None:
        if self.path == "/task":
            try:
                body = self._read_body()
            except Exception as exc:
                self._send_json(400, {"error": f"invalid JSON: {exc}"})
                return
            goal = body.get("goal", "")
            if not goal or not isinstance(goal, str):
                self._send_json(400, {"error": "goal field required"})
                return
            try:
                from mission_runner import run_mission
                results = run_mission(goal, verbose=False)
                trimmed = []
                for r in results:
                    trimmed.append({
                        "step": r.get("step"),
                        "task": r.get("task"),
                        "office": r.get("office"),
                        "result": (r.get("result", "") or "")[:500],
                    })
                self._send_json(200, {
                    "goal": goal,
                    "steps": len(results),
                    "results": trimmed,
                    "status": "done",
                })
            except Exception as exc:
                self._send_json(500, {"error": str(exc)})
        else:
            self._send_json(404, {"error": "not found"})


if __name__ == "__main__":
    port = 8001
    print(f"Boss API → http://localhost:{port}")
    HTTPServer(("", port), BossAPIHandler).serve_forever()
