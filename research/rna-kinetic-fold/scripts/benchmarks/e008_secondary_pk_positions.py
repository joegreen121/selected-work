"""E-008 pre-registered secondary: position-level check at the fluoride riboswitch PK1 nucleotides (12-16, 43-47).
For each fluoride wt cotranscriptional profile with transcript length 62-82 (window where the model places PK1),
compare scaled reactivity at PK1 nts vs other scored nts, and predicted unpaired probability (P1 vs P1pk_pkiss)."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts" / "benchmarks"))
from run_cotrans_benchmark_v2 import eq_unpaired, load, profiles  # noqa: E402
from rnakf.folding.pseudoknot import pk_ensemble  # noqa: E402

PK = set(range(12, 17)) | set(range(43, 48))
meta, vals = load(ROOT / "data" / "benchmarks" / "cotrans_probing_v2")
meta = meta[(meta.group == "fluoride_Bce") & (meta.set == "primary")]
prof = profiles(meta, vals)
rows = []
for ser, d in prof.items():
    r = meta[meta.series == ser].iloc[0]
    lead, Fm, Fe = len(r.five_prime_leader), int(r.F_model), int(r.F_eval)
    seq = r.five_prime_leader + max(meta[meta.series == ser].sequence, key=len)
    for L, dd in d.items():
        if not 62 <= L <= 82:
            continue
        reac = dd["mean"]
        win = L - Fe
        up1, _ = eq_unpaired(seq[: lead + L - Fm])
        upk = np.array(pk_ensemble(seq[: lead + L - Fm], 500, model="pkiss", seed=1)["unpaired_probability"])
        for i in reac.index:
            if 1 <= i <= win and np.isfinite(reac[i]):
                rows.append({"series": ser, "length": L, "pos": i, "is_pk1": i in PK, "reactivity": reac[i],
                             "P1_unpaired": up1[lead + i - 1], "P1pk_unpaired": upk[lead + i - 1]})
df = pd.DataFrame(rows)
out = ROOT / "experiments" / "E-008_loop_loop" / "secondary_pk1_positions.csv"
df.to_csv(out, index=False)
s = df.groupby("is_pk1")[["reactivity", "P1_unpaired", "P1pk_unpaired"]].mean().round(3)
print(s.to_string())
print("profiles:", df.groupby(["series", "length"]).ngroups)
