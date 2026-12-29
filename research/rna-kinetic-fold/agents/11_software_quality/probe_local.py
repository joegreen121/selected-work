"""AUD-004 local (in-process TestClient) probes for failures that would hang or crash the shared server.
Run: PYTHONPATH=src .env/python.exe agents/11_software_quality/probe_local.py"""
import time


def main():
    from fastapi.testclient import TestClient
    from rnakf.api.server import app, _pool
    c = TestClient(app, raise_server_exceptions=False)
    SEQ = "GGGAGCUCAACUCUCCCCCCCUUUUCCGAGGGUCAUCGGAACCAGCGGCUGGGAUCGAAACC"

    def tryit(tag, fn):
        r = fn(); print(f"[{tag}] {r.status_code} {r.text[:200]}"); return r

    n = len(SEQ)
    tryit("NaN temp", lambda: c.post("/api/predict", content=b'{"sequence":"GGGAAACCC","temperature":NaN}', headers={"Content-Type": "application/json"}))
    tryit("reac inf", lambda: c.post("/api/predict", json={"sequence": SEQ, "mode": "constrained", "reactivities": " ".join(["inf"] * n)}))

    def job(tag, payload, wait=60):
        r = c.post("/api/kinetic", json=payload)
        if r.status_code != 200:
            print(f"[{tag}] submit {r.status_code} {r.text[:200]}"); return
        jid = r.json()["job_id"]; t0 = time.time()
        while time.time() - t0 < wait:
            s = c.get(f"/api/jobs/{jid}")
            if s.status_code != 200 or s.json().get("status") != "running":
                print(f"[{tag}] {s.status_code} after {time.time()-t0:.1f}s {s.text[:200]}"); return
            time.sleep(0.5)
        print(f"[{tag}] STILL RUNNING after {wait}s (job {jid})")

    job("kinetic NaN half-life", {"sequence": SEQ, "introns": "20-40", "intron_half_lives_min": "nan", "n_draws": 1})
    job("kinetic inf half-life", {"sequence": SEQ, "introns": "20-40", "intron_half_lives_min": "inf", "n_draws": 1})
    job("kinetic inf pause", {"sequence": SEQ, "pauses": "10:inf", "n_draws": 1})
    job("kinetic 1e300 pause", {"sequence": SEQ, "pauses": "10:1e300", "n_draws": 1})
    job("kinetic rate 0.06 kb/min (below prior bound 0.3)", {"sequence": SEQ, "rate_kb_min": 0.06, "n_draws": 1}, wait=30)
    job("kinetic rate 20 kb/min (above bound 6)", {"sequence": SEQ, "rate_kb_min": 20, "n_draws": 1}, wait=30)
    for p in list(_pool._processes.values()):  # hung workers must be killed explicitly
        p.terminate()
    _pool.shutdown(wait=False, cancel_futures=True)
    import os; os._exit(0)  # hung workers would otherwise block exit


if __name__ == "__main__":
    main()
