"""Determine SHAPE-Seq (RT-stop) vs TECprobe (mutational profiling) index alignment for shared RNAs."""
import re, numpy as np, pandas as pd
from pathlib import Path
from scipy.stats import spearmanr
import sys; sys.path.insert(0, "src")
from rnakf.data_processing.rdat import read_rdat
def rows(f):
    r = read_rdat(f); out = {}
    for row in r.rows:
        if (row.get("datatype") or "").startswith("REACTIVITY"):
            m = re.match(r"Length(\d+)", row.get("ID") or "")
            if m: out[int(m.group(1))] = np.array(row.values)
    return r.sequence, out
pairs = [("FLUORSW_BZCN_0001", "CRCBFL_BZCN_0001"), ("ZTPRSW_BZCN_0001", "PFLZTP_BZCN_0001")]
for a, b in pairs:
    sa, ra = rows(Path("data/raw/rmdb_cotrans") / f"{a}.rdat")
    sb, rb = rows(Path("data/raw/rmdb_cotrans") / f"{b}.rdat")
    # align sequences: find offset of sa within sb
    k = sb.find(sa[:30]); j = sa.find(sb[:30])
    off = k if k >= 0 else -j
    print(a, b, "seq offset (b index of a[0])", off, "len", len(sa), len(sb))
    res = {s: [] for s in range(-2, 3)}
    for L in sorted(set(ra) & {x - off for x in rb}):
        A = ra[L]; B = rb[L + off]
        for s in res:
            # compare SHAPE-Seq value at 0-based index k with TECprobe nucleotide at index k + s (in a's coordinates)
            idx = [k for k in range(len(A)) if 0 <= k + s < L - 14 and k + s + off < len(B)]
            x = A[idx]; y = B[[k + s + off for k in idx]]
            ok = np.isfinite(x) & np.isfinite(y)
            if ok.sum() > 15 and np.std(x[ok]) > 0 and np.std(y[ok]) > 0:
                res[s].append(spearmanr(x[ok], y[ok]).statistic)
    print({s: round(float(np.mean(v)), 3) for s, v in res.items()}, "n lengths", len(res[0]))
    print("SHAPE-Seq values per row vs L:", {L: len(ra[L]) for L in list(ra)[:2]}, " TECprobe:", {L: len(rb[L]) for L in list(rb)[:2]})
