"""Start backend + frontend, test all endpoints, open browser."""
import subprocess, time, sys, os, json, http.client

ROOT = os.path.dirname(os.path.abspath(__file__))
BACKEND = os.path.join(ROOT, 'backend')
FRONTEND = os.path.join(ROOT, 'frontend')

print("=== Starting SmartHouse AI ===\n")

# Start backend
print("[1] Starting Python backend on port 8000...")
backend_proc = subprocess.Popen(
    [sys.executable, '-u', 'api/server.py'],
    cwd=BACKEND,
    stdout=subprocess.PIPE,
    stderr=subprocess.STDOUT,
    text=True,
    bufsize=1
)

# Wait for backend to be ready
print("    Waiting for backend...")
for i in range(30):
    time.sleep(1)
    line = backend_proc.stdout.readline()
    if line:
        print("    ", line.strip())
    if 'Application startup complete' in line:
        break
    # Check if process died
    if backend_proc.poll() is not None:
        print("    ERROR: Backend process died!")
        sys.exit(1)

# Verify backend
print("\n[2] Testing backend endpoints...")
tests = [
    ("GET /api/health", "GET", "/api/health", None),
    ("GET /api/summary", "GET", "/api/summary", None),
    ("GET /api/options", "GET", "/api/options", None),
    ("GET /api/eda", "GET", "/api/eda", None),
    ("GET /api/models", "GET", "/api/models", None),
    ("POST /api/predict", "POST", "/api/predict", json.dumps({"area_type":"Super built-up Area","location":"Whitefield","total_sqft":1200,"bath":2,"balcony":1,"bhk":2,"ready":True})),
    ("POST /api/investment", "POST", "/api/investment-analysis", json.dumps({"area_type":"Super built-up Area","location":"Whitefield","total_sqft":1200,"bath":2,"balcony":1,"bhk":2,"ready":True,"listing_price":80})),
    ("POST /api/similar", "POST", "/api/similar-properties", json.dumps({"area_type":"Super built-up Area","location":"Whitefield","total_sqft":1200,"bath":2,"balcony":1,"bhk":2,"ready":True,"k":5})),
]

all_ok = True
for name, method, path, body in tests:
    conn = http.client.HTTPConnection("127.0.0.1", 8000, timeout=10)
    headers = {"Content-Type": "application/json"} if body else {}
    conn.request(method, path, body=body, headers=headers)
    resp = conn.getresponse()
    data = resp.read().decode()
    ok = 200 <= resp.status < 300
    print(f"    {'OK' if ok else 'FAIL'} {name:<25} status={resp.status} size={len(data)}")
    if not ok:
        all_ok = False
    conn.close()

# Start frontend
print("\n[3] Starting Vite dev server on port 5173...")
frontend_proc = subprocess.Popen(
    [os.path.join(FRONTEND, 'node_modules', '.bin', 'vite'), '--host', '0.0.0.0', '--port', '5173'],
    cwd=FRONTEND,
    stdout=subprocess.PIPE,
    stderr=subprocess.STDOUT,
    text=True,
    bufsize=1
)

# Wait for frontend
for i in range(20):
    time.sleep(1)
    line = frontend_proc.stdout.readline()
    if line:
        print("    ", line.strip())
    if 'ready' in (line or '').lower():
        break
    if frontend_proc.poll() is not None:
        print("    ERROR: Frontend process died!")
        break

# Test through proxy
print("\n[4] Testing API through Vite proxy...")
for name, method, path, body in tests[:4]:
    conn = http.client.HTTPConnection("127.0.0.1", 5173, timeout=10)
    headers = {"Content-Type": "application/json"} if body else {}
    conn.request(method, path, body=body, headers=headers)
    resp = conn.getresponse()
    ok = 200 <= resp.status < 300
    print(f"    {'OK' if ok else 'FAIL'} {name:<25} status={resp.status}")
    conn.close()

# Open browser
print("\n[5] Opening browser...")
chrome = r'C:\Program Files\Google\Chrome\Application\chrome.exe'
pages = ['/', '/data', '/model', '/predict', '/invest', '/similar', '/about']
for p in pages:
    try:
        subprocess.Popen([chrome, f'http://localhost:5173{p}'], creationflags=subprocess.DETACHED_PROCESS)
        print(f"    Opened http://localhost:5173{p}")
    except Exception as e:
        print(f"    Could not open {p}: {e}")

print(f"\n{'='*50}")
print("APPLICATION IS RUNNING")
print(f"{'='*50}")
print(f"  Backend:   http://localhost:8000")
print(f"  Frontend:  http://localhost:5173")
print(f"  API Docs:  http://localhost:8000/docs")
print(f"{'='*50}")
print(f"\n  Pages opened in browser:")
for p in pages:
    print(f"    http://localhost:5173{p}")
print(f"\nPress Ctrl+C to stop both servers.")

# Keep running
try:
    while True:
        time.sleep(1)
        if backend_proc.poll() is not None:
            print("\nBackend stopped!")
            break
        if frontend_proc.poll() is not None:
            print("\nFrontend stopped!")
            break
except KeyboardInterrupt:
    print("\nShutting down...")
    backend_proc.terminate()
    frontend_proc.terminate()
    print("Done.")
