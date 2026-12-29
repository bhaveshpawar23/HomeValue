"""
_scratch.py — ENVIRONMENT PROBE (throwaway).

Checks what this machine can actually run for the React + REST-API redesign:
  - python version
  - node / npm presence + versions + registry
  - whether fastapi/flask/uvicorn are already importable
  - outbound network to pypi + npm registry
Uses subprocess (Windows CreateProcess) + urllib — NOT the broken Cygwin fork.
Writes outputs/_env_probe.json and prints a summary.
"""
from __future__ import annotations
import os, sys, json, shutil, subprocess, platform

R = {"python": sys.version.split()[0], "platform": platform.platform(), "cwd": os.getcwd()}


def run(cmd):
    """Run a shell command (cmd.exe /c ...) with a timeout; return stdout or error."""
    try:
        p = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=60)
        out = (p.stdout or "").strip() or (p.stderr or "").strip()
        return {"rc": p.returncode, "out": out[:400]}
    except Exception as e:
        return {"rc": -1, "out": f"{type(e).__name__}: {e}"}


# --- node / npm ---
R["which_node"] = shutil.which("node")
R["which_npm"] = shutil.which("npm")
R["which_npx"] = shutil.which("npx")
R["node_version"] = run("node --version")
R["npm_version"] = run("npm --version")
R["npm_registry"] = run("npm config get registry")

# --- python web frameworks already installed? ---
mods = {}
for m in ["fastapi", "uvicorn", "flask", "pydantic", "starlette", "joblib",
          "sklearn", "pandas", "numpy", "xgboost"]:
    try:
        mod = __import__(m)
        mods[m] = getattr(mod, "__version__", "unknown")
    except Exception as e:
        mods[m] = f"MISSING ({type(e).__name__})"
R["python_modules"] = mods

# --- network reachability ---
import urllib.request
def reach(url):
    try:
        req = urllib.request.Request(url, method="GET")
        with urllib.request.urlopen(req, timeout=12) as resp:
            return {"ok": True, "status": resp.status}
    except Exception as e:
        return {"ok": False, "err": f"{type(e).__name__}: {str(e)[:160]}"}

R["net_pypi"] = reach("https://pypi.org/simple/")
R["net_npm"] = reach("https://registry.npmjs.org/")
R["net_generic"] = reach("https://example.com")

os.makedirs("outputs", exist_ok=True)
with open(os.path.join("outputs", "_env_probe.json"), "w", encoding="utf-8") as f:
    json.dump(R, f, indent=2)

print(json.dumps(R, indent=2), flush=True)
print("PROBE_DONE", flush=True)
