import re, numpy as np, RNA, sys
from scipy.stats import spearmanr
sys.path.insert(0, "src")
from rnakf.data_processing.rdat import read_rdat
from rnakf.folding.thermo import fold_equilibrium
for f in sys.argv[1:]:
    r = read_rdat(f"data/raw/rmdb_cotrans/{f}.rdat")
    res = {s: [] for s in (-1, 0, 1)}
    rws = [row for row in r.rows if (row.get("datatype") or "").startswith("REACTIVITY")]
    for row in rws[-15:]:
        m = re.match(r"Length(\d+)", row.get("ID") or "")
        L = int(m.group(1)) if m else len(r.sequence) - (19 if "YXJA" in f else 0)
        up = np.array(fold_equilibrium(r.sequence[:L])["per_nucleotide"]["unpaired_probability"])
        v = np.array(row.values[:L])
        for s in res:
            idx = [k for k in range(len(v)) if 0 <= k + s < L and np.isfinite(v[k])]
            res[s].append(spearmanr(v[idx], up[[k + s for k in idx]]).statistic)
    print(f, {s: round(float(np.mean(x)), 3) for s, x in res.items()})
