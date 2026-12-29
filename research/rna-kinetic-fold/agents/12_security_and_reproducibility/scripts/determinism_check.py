"""AUD-005: run the prediction pipeline under two PYTHONHASHSEED values and compare outputs (minus run ids/timings)."""
import json, os, subprocess, sys
CODE = r'''
import json
from rnakf.prediction.pipeline import PredictionRequest, predict
seq = "GGGAGCUCAACUCUCCCCCCCUUUUCCGAGGGUCAUCGGAACCAGCGGCUGGGAUCGAAACCACUUCGGUCUCGGGACCAAGAAAUCCCGGCUC"
r = predict(PredictionRequest(sequence=seq, name="x", n_samples=500, seed=7))
def strip(o):
    if isinstance(o, dict):
        return {k: strip(v) for k, v in o.items() if not any(s in k.lower() for s in ("run_id", "time", "seconds", "timestamp", "date"))}
    if isinstance(o, list):
        return [strip(v) for v in o]
    return o
print(json.dumps(strip(r), sort_keys=True, default=str))
'''
outs = []
for seed in ("0", "1", "98765"):
    env = dict(os.environ, PYTHONHASHSEED=seed)
    outs.append(subprocess.run([sys.executable, "-c", CODE], env=env, capture_output=True, text=True, check=True).stdout)
a = [json.loads(o) for o in outs]
print("identical across hash seeds:", all(x == a[0] for x in a), "| bytes:", [len(o) for o in outs])
if not all(x == a[0] for x in a):
    def diff(x, y, p=""):
        if type(x) != type(y): print("type", p); return
        if isinstance(x, dict):
            for k in set(x) | set(y): diff(x.get(k), y.get(k), p + "/" + k)
        elif isinstance(x, list):
            if len(x) != len(y): print("len", p); return
            for i, (u, v) in enumerate(zip(x, y)): diff(u, v, f"{p}[{i}]")
        elif x != y: print("diff", p, str(x)[:60], str(y)[:60])
    for x in a[1:]: diff(a[0], x)
