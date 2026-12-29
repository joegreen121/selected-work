"""AUD-004: parallel kinetic submissions (checks the 4-running-job cap under concurrency)."""
import concurrent.futures as cf, sys, requests
B = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8765"
SEQ = "GGGAGCUCAACUCUCCCCCCCUUUUCCGAGGGUCAUCGGAACCAGCGGCUGGGAUCGAAACC"
def sub(i):
    r = requests.post(B + "/api/kinetic", json={"sequence": SEQ, "n_draws": 1, "seed": i}, timeout=60)
    return r.status_code
with cf.ThreadPoolExecutor(12) as ex:
    codes = list(ex.map(sub, range(12)))
print("12 parallel submissions ->", codes, "accepted:", codes.count(200))
