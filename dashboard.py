"""Boss System Dashboard — live web UI, stdlib only."""
from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

DIRECTOR_DIR = Path(__file__).resolve().parent
TASKS_FILE = DIRECTOR_DIR / "TASKS.md"
MISSION_FILE = DIRECTOR_DIR / "boss-system" / "missions" / "current.md"
SELFBUILD_LOG = DIRECTOR_DIR / "boss-system" / "logs" / "selfbuild.log"
LOG_DIR = DIRECTOR_DIR / "boss-system" / "logs"

CSS = """
body { background: #0d0d0d; color: #00ff41; font-family: monospace; margin: 20px; }
pre  { background: #1a1a1a; padding: 12px; border: 1px solid #00ff41;
       max-height: 400px; overflow-y: auto; white-space: pre-wrap; font-size: 13px; }
a    { color: #00bfff; }
h1, h2 { color: #00ff41; }
nav  { margin-bottom: 20px; }
nav a { margin-right: 15px; }
"""

LOG_MAP = {
    "selfbuild": "selfbuild.log",
    "director": "director.log",
    "office1": "office1.log",
    "office2": "office2.log",
    "office3": "office3.log",
}


def _read_tail(path: Path, n_lines: int) -> str:
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
        return "\n".join(lines[-n_lines:])
    except (FileNotFoundError, OSError):
        return ""


def _read_file(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except (FileNotFoundError, OSError):
        return ""


def _count_tasks(path: Path, marker: str) -> int:
    try:
        return sum(1 for line in path.read_text(encoding="utf-8").splitlines() if marker in line)
    except (FileNotFoundError, OSError):
        return 0


def _html_head(title: str, refresh: int = 5) -> str:
    return (
        f"<!DOCTYPE html><html><head><title>{title}</title>"
        f'<meta http-equiv="refresh" content="{refresh}">'
        f"<style>{CSS}</style></head><body>"
        f"<h1>{title}</h1>"
    )


def _nav() -> str:
    return (
        "<nav>"
        '<a href="/">Home</a>'
        '<a href="/logs/selfbuild">selfbuild</a>'
        '<a href="/logs/office3">office3</a>'
        '<a href="/api/status">API</a>'
        "</nav>"
    )


def _html_tail() -> str:
    return "</body></html>"


class BossHandler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_GET(self):
        path = self.path.split("?")[0]

        if path == "/":
            self._serve_home()
        elif path == "/api/status":
            self._serve_api_status()
        elif path.startswith("/logs/"):
            office = path[len("/logs/"):]
            self._serve_log(office)
        elif path.startswith("/stream/"):
            name = path[len("/stream/"):]
            self._serve_sse(name)
        else:
            self._send_text("404 Not Found", 404)

    def _serve_home(self):
        mission = _read_file(MISSION_FILE) or "(file not found)"
        tasks = _read_file(TASKS_FILE) or "(file not found)"
        selfbuild = _read_tail(SELFBUILD_LOG, 50) or "(file not found)"
        body = (
            f"{_html_head('Boss System Dashboard')}"
            f"{_nav()}"
            f"<h2>Active Mission</h2><pre>{_esc(mission)}</pre>"
            f"<h2>Task Queue (TASKS.md)</h2><pre>{_esc(tasks)}</pre>"
            f"<h2>Selfbuild Log (last 50 lines)</h2><pre>{_esc(selfbuild)}</pre>"
            f"{_html_tail()}"
        )
        self._send_html(body)

    def _serve_log(self, office: str):
        if office not in LOG_MAP:
            self._send_text(f"404 — unknown log: {office}", 404)
            return
        log_file = LOG_DIR / LOG_MAP[office]
        content = _read_tail(log_file, 100) or "(no content)"
        body = (
            f"{_html_head(f'Log: {office}', refresh=3)}"
            f"{_nav()}"
            f"<h2>{office}</h2><pre>{_esc(content)}</pre>"
            f"{_html_tail()}"
        )
        self._send_html(body)

    def _serve_api_status(self):
        data = {
            "tasks_pending": _count_tasks(TASKS_FILE, "- [ ]"),
            "tasks_done": _count_tasks(TASKS_FILE, "- [x]"),
            "active_mission": (_read_file(MISSION_FILE) or "")[:120],
            "selfbuild_log_bytes": SELFBUILD_LOG.stat().st_size if SELFBUILD_LOG.exists() else 0,
        }
        self._send_json(data)

    def _serve_sse(self, name: str):
        if name not in LOG_MAP:
            self._send_text("404", 404)
            return
        log_file = LOG_DIR / LOG_MAP[name]
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()
        offset = 0
        try:
            if log_file.exists():
                offset = log_file.stat().st_size
            while True:
                if log_file.exists():
                    size = log_file.stat().st_size
                    if size > offset:
                        chunk = log_file.read_bytes()[offset:size].decode(errors="replace")
                        for line in chunk.splitlines():
                            self.wfile.write(f"data: {line}\n\n".encode())
                        offset = size
                import time
                time.sleep(1)
        except (BrokenPipeError, ConnectionResetError):
            pass

    def _send_html(self, body: str):
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(body.encode("utf-8"))

    def _send_json(self, data: dict):
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(data).encode("utf-8"))

    def _send_text(self, text: str, code: int = 200):
        self.send_response(code)
        self.send_header("Content-Type", "text/plain")
        self.end_headers()
        self.wfile.write(text.encode("utf-8"))


def _esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


if __name__ == "__main__":
    port = 9000
    print(f"Boss Dashboard → http://localhost:{port}")
    HTTPServer(("", port), BossHandler).serve_forever()
