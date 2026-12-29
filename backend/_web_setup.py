"""
_web_setup.py — run npm install / build for the React frontend.

Git-Bash `fork()` is broken on this box, so we cannot shell out from Bash. But
Python's subprocess uses Windows CreateProcess, which works. This harness binds
an HTTP port immediately (so the preview tool registers a live server and lets us
poll logs), then runs the requested npm command in `web/` on a background thread,
streaming its output. When finished it writes a status file and prints a sentinel.

Usage:  python -u _web_setup.py <port> <mode>
        mode = install | build | ci
"""
from __future__ import annotations

import http.server
import json
import os
import socketserver
import subprocess
import sys
import threading

ROOT = os.path.dirname(os.path.abspath(__file__))
WEB = os.path.join(ROOT, "web")
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8773
MODE = sys.argv[2] if len(sys.argv) > 2 else "install"

STATUS = {"mode": MODE, "state": "starting", "rc": None, "steps": []}
STATUS_PATH = os.path.join(ROOT, "outputs", "_web_setup_status.json")


def write_status() -> None:
    os.makedirs(os.path.dirname(STATUS_PATH), exist_ok=True)
    with open(STATUS_PATH, "w", encoding="utf-8") as f:
        json.dump(STATUS, f, indent=2)


def run(cmd: str) -> int:
    """Run a shell command in web/, streaming output line by line."""
    print(f"\n[web-setup] $ {cmd}", flush=True)
    STATUS["steps"].append({"cmd": cmd, "rc": None})
    write_status()
    proc = subprocess.Popen(cmd, shell=True, cwd=WEB, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, text=True, bufsize=1)
    assert proc.stdout is not None
    for line in proc.stdout:
        print(line.rstrip(), flush=True)
    proc.wait()
    STATUS["steps"][-1]["rc"] = proc.returncode
    write_status()
    print(f"[web-setup] exit {proc.returncode}: {cmd}", flush=True)
    return proc.returncode


def worker() -> None:
    STATUS["state"] = "running"
    write_status()
    rc = 0
    try:
        if not os.path.isdir(WEB):
            raise FileNotFoundError(f"web/ not found at {WEB}")
        if MODE in ("install", "ci"):
            npm_cmd = "npm ci" if MODE == "ci" else "npm install"
            rc = run(npm_cmd)
        elif MODE == "build":
            rc = run("npm run build")
        else:
            raise ValueError(f"unknown mode: {MODE}")
    except Exception as exc:  # noqa: BLE001
        print(f"[web-setup] ERROR: {type(exc).__name__}: {exc}", flush=True)
        rc = -1
    STATUS["state"] = "done"
    STATUS["rc"] = rc
    write_status()
    print(f"[web-setup] ===== WEB_SETUP_DONE rc={rc} =====", flush=True)


class Handler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):  # noqa: N802
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(STATUS).encode())

    def log_message(self, *_args):  # silence access logs
        pass


def main() -> None:
    print(f"[web-setup] mode={MODE} web={WEB}", flush=True)
    print(f"[web-setup] status http://127.0.0.1:{PORT}/", flush=True)
    write_status()
    threading.Thread(target=worker, daemon=True).start()
    socketserver.TCPServer.allow_reuse_address = True
    with socketserver.TCPServer(("127.0.0.1", PORT), Handler) as httpd:
        httpd.serve_forever()


if __name__ == "__main__":
    main()
