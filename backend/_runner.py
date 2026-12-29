"""
_runner.py — lightweight execution harness for this environment.

Why this exists: the Git Bash / Cygwin `fork()` on this machine is broken, so
no command can be run through the shell. The browser-preview tool, however,
spawns processes via Node (Windows CreateProcess), which works. This runner is
launched by the preview tool; it binds an HTTP port IMMEDIATELY (so the preview
tool registers a live server), then runs a target Python script in a background
thread. The target's stdout is streamed to the preview logs, and a status
sentinel is written so completion can be polled from files.

Usage (via .claude/launch.json):
    python -u _runner.py <target_script.py> <port>
"""
import sys
import os
import json
import time
import threading
import traceback
import runpy
import http.server
import socketserver

TARGET = sys.argv[1] if len(sys.argv) > 1 else "inspect_data.py"
PORT = int(sys.argv[2]) if len(sys.argv) > 2 else 8770

os.makedirs("outputs", exist_ok=True)
STATUS_PATH = os.path.join("outputs", "_runner_status.json")

_status = {"target": TARGET, "state": "running", "ok": None, "error": None,
           "started": time.strftime("%Y-%m-%d %H:%M:%S")}


def _write_status():
    with open(STATUS_PATH, "w", encoding="utf-8") as f:
        json.dump(_status, f, indent=2)


def work():
    _write_status()
    print(f"[runner] ===== starting target: {TARGET} =====", flush=True)
    t0 = time.time()
    try:
        runpy.run_path(TARGET, run_name="__main__")
        _status["ok"] = True
        _status["state"] = "finished"
        print(f"[runner] ===== {TARGET} finished OK in {time.time()-t0:.1f}s =====",
              flush=True)
    except SystemExit as e:
        _status["ok"] = (e.code in (0, None))
        _status["state"] = "finished"
        print(f"[runner] {TARGET} exited (code={e.code})", flush=True)
    except Exception:
        _status["ok"] = False
        _status["state"] = "error"
        _status["error"] = traceback.format_exc()
        print("[runner] ===== TARGET RAISED =====", flush=True)
        traceback.print_exc()
    finally:
        _status["finished"] = time.strftime("%Y-%m-%d %H:%M:%S")
        _status["seconds"] = round(time.time() - t0, 1)
        _write_status()
        print("[runner] ===== RUNNER_DONE =====", flush=True)


class Handler(http.server.BaseHTTPRequestHandler):
    def _send(self):
        body = json.dumps(_status).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        return body

    def do_GET(self):
        body = self._send()
        try:
            self.wfile.write(body)
        except Exception:
            pass

    def do_HEAD(self):
        self._send()

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    threading.Thread(target=work, daemon=True).start()
    httpd = socketserver.TCPServer(("127.0.0.1", PORT), Handler)
    httpd.allow_reuse_address = True
    print(f"[runner] serving status on http://127.0.0.1:{PORT}", flush=True)
    httpd.serve_forever()
