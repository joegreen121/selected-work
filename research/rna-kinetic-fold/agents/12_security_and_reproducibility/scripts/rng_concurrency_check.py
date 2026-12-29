"""AUD-005: does RNA.init_rand (process-global RNG) make seeded sampling non-reproducible under thread concurrency
(as in the FastAPI threadpool with 4 prediction slots)?"""
import threading, hashlib, RNA
from rnakf.folding.thermo import sample_structures
seqA = "GGGAGCUCAACUCUCCCCCCCUUUUCCGAGGGUCAUCGGAACCAGCGGCUGGGAUCGAAACCACUUCGGUCUCGGGACCAAGAAAUCCCGGCUC" * 3
seqB = seqA[::-1]
def fc(s):
    md = RNA.md(); md.uniq_ML = 1; f = RNA.fold_compound(s, md); _, e = f.mfe(); f.exp_params_rescale(e); f.pf(); return f
def h(x): return hashlib.sha256("".join(x).encode()).hexdigest()[:12]
fa, fb = fc(seqA), fc(seqB)
ref = h(sample_structures(fa, 2000, 1))
diff = 0
for trial in range(10):
    res = {}
    ts = [threading.Thread(target=lambda: res.__setitem__("A", h(sample_structures(fa, 2000, 1)))),
          threading.Thread(target=lambda: res.__setitem__("B", h(sample_structures(fb, 2000, 1))))]
    [t.start() for t in ts]; [t.join() for t in ts]
    diff += res["A"] != ref
print("n samples", len(sample_structures(fa, 2000, 1))); print(f"serial ref {ref}; concurrent runs differing from serial: {diff}/10")
