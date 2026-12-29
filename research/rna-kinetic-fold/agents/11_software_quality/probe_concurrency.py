"""AUD-004: seeded reproducibility under concurrent requests + event-loop responsiveness during heavy predictions."""
import concurrent.futures as cf, json, random, sys, time, threading
import requests
B = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8765"
random.seed(3)
seqs = ["".join(random.choice("ACGU") for _ in range(400)) for _ in range(6)]

def fp(res):
    a = res["alternatives"]
    return json.dumps([[c["structure"], c["cluster_size"]] for c in a["clusters"]] +
                      [[t["structure"], t["sample_count"]] for t in a["most_frequent_structures"]] +
                      [res["loop_loop"]["p_any_crossing_helix"] if res["loop_loop"] else None])

def run(s):
    r = requests.post(B + "/api/predict", json={"sequence": s, "n_samples": 1000, "seed": 5}, timeout=600)
    if r.status_code != 200:
        return f"HTTP {r.status_code}: {r.text[:150]}"
    return fp(r.json()["results"][0])

print("start", flush=True)
serial = [run(s) for s in seqs]
with cf.ThreadPoolExecutor(6) as ex:
    conc = list(ex.map(run, seqs))
print("serial == concurrent (same seed) per sequence:", [a == b for a, b in zip(serial, conc)])
print("serial repeat identical:", run(seqs[0]) == serial[0])

# event loop responsiveness while 4 heavy predictions run
big = "".join(random.choice("ACGU") for _ in range(2000))
lat = []
stop = threading.Event()
def ping():
    while not stop.is_set():
        t0 = time.time()
        try:
            requests.get(B + "/api/health", timeout=120); lat.append(time.time() - t0)
        except Exception as e:
            lat.append(float("inf"))
        time.sleep(0.2)
th = threading.Thread(target=ping); th.start()
t0 = time.time()
with cf.ThreadPoolExecutor(5) as ex:
    codes = list(ex.map(lambda _: requests.post(B + "/api/predict", json={"sequence": big, "n_samples": 1000}, timeout=900).status_code, range(5)))  # 5 > 4 slots
stop.set(); th.join()
print(f"5 x 3000-nt predictions: codes {codes} wall {time.time()-t0:.0f}s; /api/health latency max {max(lat):.2f}s median {sorted(lat)[len(lat)//2]:.3f}s n={len(lat)}")
