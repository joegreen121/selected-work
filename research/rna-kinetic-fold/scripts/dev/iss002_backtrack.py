import sys, pandas as pd, RNA
sys.path.insert(0, "src")
from rnakf.folding.thermo import fold_equilibrium, sample_structures
d = pd.concat([pd.read_parquet("data/raw/hf_multimolecule_bprna-new/test.parquet").head(10),
               pd.read_parquet("data/raw/hf_multimolecule_archiveii/test.parquet")])
d = d[d.sequence.str.len() <= 1000]
d = d.assign(L=d.sequence.str.len()).sort_values("L", ascending=False).head(25)
bad = 0
for r in d.itertuples():
    seq = r.sequence.upper().replace("T", "U")
    if set(seq) - set("ACGU"):
        continue
    eq = fold_equilibrium(seq)
    s = sample_structures(eq["fold_compound"], 500, seed=1)
    if len(s) != 500 or any(len(x) != len(seq) for x in s):
        bad += 1
        print("SHORT", r.id, len(seq), len(s))
print("checked", len(d), "bad", bad)
