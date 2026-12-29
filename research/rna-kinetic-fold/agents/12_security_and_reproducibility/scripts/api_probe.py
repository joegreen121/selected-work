"""AUD-005: local in-process API probes (FastAPI TestClient; no network)."""
import json, time
from fastapi.testclient import TestClient
from rnakf.api import server
c = TestClient(server.app)
body = {"sequence": ">a<img src=x onerror=alert(1)>\nGGGAAACCC"}
r = c.post("/api/predict", content=json.dumps(body), headers={"Content-Type": "text/plain"})
print("text/plain POST (CSRF simple request):", r.status_code)
r = c.post("/api/predict", json=body)
print("XSS-name predict:", r.status_code, "name returned raw:", r.json()["results"][0]["input"]["name"] if r.status_code == 200 else r.text[:120])
r = c.post("/api/predict", json={"sequence": ">x<script>\nGGGXXX"})
print("error echo:", r.status_code, r.json())
r = c.get("/static/../src/rnakf/api/server.py"); print("traversal ../:", r.status_code)
r = c.get("/static/%2e%2e/%2e%2e/DIRECTIVE.md"); print("traversal encoded:", r.status_code)
r = c.get("/api/jobs/../../etc"); print("jobs path:", r.status_code)
r = c.post("/api/export", json={"result": {"schema": "rnakf.prediction/1", "input": {"name": "../../evil\"\r\nX: y"}}, "format": "bundle"})
print("export malformed:", r.status_code, r.headers.get("content-disposition"), r.text[:100])
r = c.options("/api/predict", headers={"Origin": "http://evil.example", "Access-Control-Request-Method": "POST"})
print("CORS preflight:", r.status_code, r.headers.get("access-control-allow-origin"))
r = c.post("/api/predict", json={"sequence": "A" * 3001}); print("3001 nt:", r.status_code)
import sys
L = int(sys.argv[1]) if len(sys.argv) > 1 else 3000
N = int(sys.argv[2]) if len(sys.argv) > 2 else 5000
seq = ("GGGAAACCCU" * 400)[:L]
t = time.time()
try:
    r = c.post("/api/predict", json={"sequence": seq, "n_samples": N}); st = r.status_code
except Exception as e:
    st = type(e).__name__ + ": " + str(e)[:120]
print(f"single request {L} nt, {N} samples: {st} in {time.time()-t:.1f}s")
