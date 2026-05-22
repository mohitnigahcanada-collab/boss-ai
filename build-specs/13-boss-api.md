# Spec: ~/Desktop/director/boss_api.py

## Target file
~/Desktop/director/boss_api.py  (NEW)

## Purpose
HTTP API server so any external tool, script, or webhook can trigger Boss System
tasks without using the CLI. Stdlib only. Runs on port 8001.

## Run
~/langgraph-env/bin/python boss_api.py
# Serves on http://localhost:8001

---

## Endpoints

### POST /task
Request body (JSON): {"goal": "write a hello world python script"}
- Parse JSON body from request
- Validate: "goal" key must exist and be non-empty string
- If invalid: return 400 with {"error": "goal field required"}
- Call: from mission_runner import run_mission; results = run_mission(goal, verbose=False)
- Return 200 with:
  {
    "goal": "<goal>",
    "steps": <len(results)>,
    "results": [
      {"step": 1, "task": "...", "office": "...", "result": "...(first 500 chars)..."},
      ...
    ],
    "status": "done"
  }
- On exception: return 500 with {"error": str(exc)}

### GET /status
Return 200 with JSON:
{
  "service": "Boss System API",
  "port": 8001,
  "python": "~/langgraph-env/bin/python",
  "director_ready": true/false  (try importing director — true if no error)
}

### GET /health
Return 200 with JSON: {"ok": true}
(Used for load balancer / uptime checks)

### GET /lessons
Return 200 with JSON from lesson_store.summary()
If lesson_store not available: return {"error": "lesson_store not available"}

---

## Implementation structure

```python
from http.server import BaseHTTPRequestHandler, HTTPServer
import json, sys
from pathlib import Path
DIRECTOR_DIR = Path(__file__).resolve().parent

class BossAPIHandler(BaseHTTPRequestHandler):
    def log_message(self, *a): pass  # suppress access logs

    def _send_json(self, code, data):
        body = json.dumps(data, default=str).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _read_body(self) -> dict:
        length = int(self.headers.get("Content-Length", 0))
        if length == 0: return {}
        return json.loads(self.rfile.read(length))

    def do_GET(self): ...
    def do_POST(self): ...

if __name__ == "__main__":
    port = 8001
    print(f"Boss API → http://localhost:{port}")
    HTTPServer(("", port), BossAPIHandler).serve_forever()
```

## Constraints
- Stdlib + mission_runner + lesson_store imports only
- No Flask, no aiohttp
- All endpoints must respond within 1s (except POST /task which may take longer)
- Thread-safe: HTTPServer already handles one request at a time (no async needed)

---

## Verification
~/langgraph-env/bin/python boss_api.py &
API_PID=$!
sleep 2

# Health check
~/langgraph-env/bin/python -c "
import urllib.request, json
r = urllib.request.urlopen('http://localhost:8001/health')
d = json.loads(r.read())
assert d.get('ok') == True
print('GET /health OK:', d)
"

# Status check
~/langgraph-env/bin/python -c "
import urllib.request, json
r = urllib.request.urlopen('http://localhost:8001/status')
d = json.loads(r.read())
assert 'service' in d
print('GET /status OK:', d)
"

kill $API_PID 2>/dev/null
echo "boss_api PASS"
