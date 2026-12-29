"""AUD-004 API probes against a running server (default http://127.0.0.1:8765). Non-destructive except bounded load."""
import json, sys, time, io, zipfile, concurrent.futures as cf
import requests

B = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8765"
SEQ = "GGGAGCUCAACUCUCCCCCCCUUUUCCGAGGGUCAUCGGAACCAGCGGCUGGGAUCGAAACC"

def show(tag, r):
    body = r.text[:160].replace("\n", "\n")
    print(f"[{tag}] {r.status_code} {body}")

def post(path, payload=None, data=None, headers=None):
    return requests.post(B + path, json=payload, data=data, headers=headers, timeout=300)

# --- malformed / odd input
show("malformed json", post("/api/predict", data=b"{not json", headers={"Content-Type": "application/json"}))
show("wrong type", post("/api/predict", {"sequence": 123}))
show("empty", post("/api/predict", {"sequence": "   "}))
show("IUPAC", post("/api/predict", {"sequence": "ACGUN"}))
show("unicode seq", post("/api/predict", {"sequence": "ACGUßACGU"}))
show("unicode ws", post("/api/predict", {"sequence": "GGGG AAAA CCCC"}))
show("fasta empty rec", post("/api/predict", {"sequence": ">a\n>b\nGGGAAACCC"}))
show("fasta header only", post("/api/predict", {"sequence": ">only"}))
show("fasta 21 recs", post("/api/predict", {"sequence": "".join(f">s{i}\nGGGAAACCC\n" for i in range(21))}))
show("len 3001", post("/api/predict", {"sequence": "A" * 3001}))
show("NaN temp", post("/api/predict", data=b'{"sequence":"GGGAAACCC","temperature":NaN}', headers={"Content-Type": "application/json"}))
show("neg samples", post("/api/predict", {"sequence": "GGGAAACCC", "n_samples": -1}))
show("temp 100", post("/api/predict", {"sequence": SEQ, "temperature": 100}))
show("temp 0", post("/api/predict", {"sequence": SEQ, "temperature": 0}))
show("footprint > len", post("/api/predict", {"sequence": "GGGAAACCCU", "polymerase_footprint_nt": 40}))
show("len1", post("/api/predict", {"sequence": "A"}))
n = len(SEQ)
show("reac inf", post("/api/predict", {"sequence": SEQ, "mode": "constrained", "reactivities": " ".join(["inf"] * n)}))
show("reac neg", post("/api/predict", {"sequence": SEQ, "mode": "constrained", "reactivities": " ".join(["-5"] * n)}))
show("reac 1e308", post("/api/predict", {"sequence": SEQ, "mode": "constrained", "reactivities": " ".join(["1e308"] * n)}))
show("reac comment", post("/api/predict", {"sequence": SEQ, "mode": "constrained", "reactivities": "# hdr\n" + " ".join(["0.5"] * n)}))
show("reac 2-col perline", post("/api/predict", {"sequence": "GGGAAACCCU", "mode": "constrained", "reactivities": "0.1 0.2\n0.3 0.4\n0.5 0.6\n0.7 0.8\n0.9 1.0"}))
show("introns reversed", post("/api/predict", {"sequence": SEQ, "introns": "30-20"}))
show("introns 0", post("/api/predict", {"sequence": SEQ, "introns": "0-5"}))
show("unicode name", post("/api/predict", {"sequence": ">序列一\nGGGAAACCC"}))

# --- exports
res = post("/api/predict", {"sequence": ">t1\n" + SEQ, "seed": 7}).json()["results"][0]
def exp(fmt, r):
    return post("/api/export", {"result": r, "format": fmt})
from_pairs = lambda db: sorted((i, j) for i, j in __import__("rnakf.folding.structure_utils", fromlist=["x"]).pairs_from_db(db))
for fmt in ["vienna", "ct_mfe", "ct_mea", "json", "nucleotides_csv", "bpp_csv", "alternatives_csv", "fasta", "bundle"]:
    r = exp(fmt, res); print(f"[export {fmt}] {r.status_code} {len(r.content)} bytes {r.headers.get('content-disposition')}")
ct = exp("ct_mfe", res).text.splitlines()
ctpairs = sorted({tuple(sorted((int(l.split()[0]), int(l.split()[4])))) for l in ct[1:] if int(l.split()[4])})
print("CT pairs == dot-bracket pairs:", ctpairs == from_pairs(res["mfe"]["structure"]), "n header", ct[0])
vi = exp("vienna", res).text.splitlines(); print("vienna mfe line ok:", vi[2].startswith(res["mfe"]["structure"]))
csv = exp("nucleotides_csv", res).text.splitlines()
ok = all(abs(float(l.split(",")[3]) - res["per_nucleotide"]["paired_probability"][k]) < 1e-9 for k, l in enumerate(csv[1:]))
print("nucleotide csv rows", len(csv) - 1, "== length", res["input"]["length"], "values match", ok)
z = zipfile.ZipFile(io.BytesIO(exp("bundle", res).content)); print("bundle files", z.namelist(), "json equal:", json.loads(z.read("prediction.json")) == res)
# unicode name export
ur = post("/api/predict", {"sequence": ">序列\nGGGAAACCC"})
if ur.status_code == 200:
    show("export unicode-name json", exp("json", ur.json()["results"][0]))
    show("export unicode-name bundle", exp("bundle", ur.json()["results"][0]))
# tampered
t = json.loads(json.dumps(res)); t["mfe"]["structure"] = t["mfe"]["structure"][:-5]; show("tamper short struct ct", exp("ct_mfe", t))
t = json.loads(json.dumps(res)); t["mfe"]["structure"] = t["mfe"]["structure"] + "(((...)))"; r = exp("ct_mfe", t); show("tamper long struct ct", r)
t = json.loads(json.dumps(res)); t["mfe"]["structure"] = "((" + t["mfe"]["structure"][2:]; show("tamper unbalanced", exp("ct_mfe", t))
t = json.loads(json.dumps(res)); t["input"] = "x"; show("tamper input str", exp("json", t))
t = json.loads(json.dumps(res)); t["per_nucleotide"]["paired_probability"] = []; show("tamper short pn", exp("nucleotides_csv", t))
t = json.loads(json.dumps(res)); t["input"]["name"] = "a\n>evil\nGGG"; show("tamper name newline fasta", exp("fasta", t))
t = json.loads(json.dumps(res)); t["mfe"]["energy"] = "x"; show("tamper energy str", exp("vienna", t))
show("export not result", post("/api/export", {"result": {"schema": "rnakf.prediction/1"}, "format": "bundle"}))
show("export kinetic schema", post("/api/export", {"result": {"schema": "rnakf.kinetic/1"}, "format": "json"}))

# --- static traversal
for p in ["/static/../../../pyproject.toml", "/static/..%2f..%2fpyproject.toml", "/static/%2e%2e/%2e%2e/README.md", "/static/demo/../index.html", "/static/..\..\README.md", "/static/..%5c..%5cREADME.md"]:
    r = requests.get(B + p, timeout=10); print(f"[static {p}] {r.status_code} {r.text[:40]!r}")
r = requests.get(B + "/docs", timeout=10); print("[docs]", r.status_code)
r = requests.get(B + "/api/jobs/" + "../" * 3, timeout=10); print("[jobs traversal]", r.status_code)
