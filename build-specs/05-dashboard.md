# Spec: ~/Desktop/director/dashboard.py (OVERWRITE existing file)

## Target file
~/Desktop/director/dashboard.py  ← overwrite completely

## Purpose
Live web dashboard for the Boss System. Dark terminal aesthetic.
Stdlib only — no Flask, no aiohttp, no external packages.

## Run
~/langgraph-env/bin/python dashboard.py
# Serves on http://localhost:9000

---

## Routes

### GET /
Returns HTML page. Content:
- Title: "Boss System Dashboard"
- Nav: links to / | /logs/selfbuild | /logs/office3 | /api/status
- Section "Active Mission": read boss-system/missions/current.md, wrap in <pre>
- Section "Task Queue (TASKS.md)": read TASKS.md, wrap in <pre>
- Section "Selfbuild Log (last 50 lines)": last 50 lines of boss-system/logs/selfbuild.log, wrap in <pre>
- Auto-refresh: <meta http-equiv="refresh" content="5">
- If any file missing: show "(file not found)" in that section

### GET /logs/<office>
office values: selfbuild | director | office1 | office2 | office3
Log file map:
  selfbuild → boss-system/logs/selfbuild.log
  director  → boss-system/logs/director.log
  office1   → boss-system/logs/office1.log
  office2   → boss-system/logs/office2.log
  office3   → boss-system/logs/office3.log
Returns HTML: title "Log: <office>", last 100 lines in <pre>, auto-refresh 3s
404 if office name not in map

### GET /api/status
Returns JSON (Content-Type: application/json):
{
  "tasks_pending": count of "- [ ]" lines in TASKS.md (0 if missing),
  "tasks_done":    count of "- [x]" lines in TASKS.md (0 if missing),
  "active_mission": first 120 chars of boss-system/missions/current.md ("" if missing),
  "selfbuild_log_bytes": size of boss-system/logs/selfbuild.log in bytes (0 if missing)
}

### GET /stream/selfbuild  (Server-Sent Events)
Headers: Content-Type: text/event-stream\r\nCache-Control: no-cache\r\n\r\n
Tail boss-system/logs/selfbuild.log:
  - Track offset (start at end of file)
  - Every 1 second: read new bytes, split into lines
  - For each new line: send "data: <line>\n\n"
  - Keep connection open until client disconnects (catch BrokenPipeError)

---

## CSS (inline, apply to all HTML pages)
```css
body { background: #0d0d0d; color: #00ff41; font-family: monospace; margin: 20px; }
pre  { background: #1a1a1a; padding: 12px; border: 1px solid #00ff41;
       max-height: 400px; overflow-y: auto; white-space: pre-wrap; font-size: 13px; }
a    { color: #00bfff; }
h1, h2 { color: #00ff41; }
nav  { margin-bottom: 20px; }
nav a { margin-right: 15px; }
```

---

## Implementation structure
Use http.server.BaseHTTPRequestHandler subclass.
DIRECTOR_DIR = Path(__file__).resolve().parent

def _read_tail(path, n_lines):
    # Read last n lines of file. Return "" if missing.

def _read_file(path):
    # Read entire file. Return "" if missing.

def _count_tasks(path, marker):
    # Count lines containing marker in file. Return 0 if missing.

class BossHandler(BaseHTTPRequestHandler):
    def log_message(self, *a): pass  # suppress access logs
    def do_GET(self):
        # route on self.path

if __name__ == "__main__":
    from http.server import HTTPServer
    port = 9000
    print(f"Boss Dashboard → http://localhost:{port}")
    HTTPServer(("", port), BossHandler).serve_forever()

---

## Verification
~/langgraph-env/bin/python dashboard.py &
DASH_PID=$!
sleep 2
python3 -c "
import urllib.request, json
r = urllib.request.urlopen('http://localhost:9000/api/status')
d = json.loads(r.read())
print(d)
assert 'tasks_pending' in d
assert 'tasks_done' in d
print('dashboard PASS')
"
kill $DASH_PID
