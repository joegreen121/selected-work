"""AUD-007 part 2: checks of specific claims in E-011_holdout_setA_results.md (written after reading it)."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[2]
s = pd.read_csv(ROOT / "experiments" / "E-011_holdout_tecprobe" / "scores.csv")
rng = np.random.default_rng(7008)
sys.stdout.reconfigure(encoding="utf-8")


def mbb(v, block, n=5000):
    m = len(v)
    k = int(np.ceil(m / block))
    ext = np.concatenate([v, v[:block]])
    st = rng.integers(0, m, size=(n, k))
    idx = (st[:, :, None] + np.arange(block)).reshape(n, -1)[:, :m]
    return ext[idx].mean(axis=1)


def nob(v, block, n=5000):
    bl = [v[i:i + block] for i in range(0, len(v), block)]
    return np.array([np.concatenate([bl[j] for j in rng.integers(0, len(bl), len(bl))]).mean() for _ in range(n)]), len(bl)


print("== Set C block-count problem (developer used non-overlapping blocks of 30)")
for g in ("fluoride_Bce_DMS", "ZTP_Cbe_DMS", "CBAG4P_Cba_DMS"):
    pv = s[(s.set == "primary") & (s.group == g)].pivot_table(index="length", columns="predictor", values="spearman").sort_index()
    for lab, a, b, lv in (("P1-P0 95%", "P1_eq_footprint", "P0_eq_full", (2.5, 97.5)),
                          ("K-P1 90%", "K_kinetic", "P1_eq_footprint", (5, 95))):
        v = (pv[a] - pv[b]).dropna().to_numpy()
        bs, nb = nob(v, 30)
        line = f"{g:<18} {lab}: mean {v.mean():+.3f}  NOB30 ({nb} blocks) [{np.percentile(bs, lv[0]):+.3f},{np.percentile(bs, lv[1]):+.3f}]"
        for blk in (5, 10, 15):
            b2 = mbb(v, blk)
            line += f" | MBB{blk} [{np.percentile(b2, lv[0]):+.3f},{np.percentile(b2, lv[1]):+.3f}]"
        print(line)

print("\n== Series-level inference for glycine variants (unit = construct)")
t = pd.read_csv(Path(__file__).with_name("aud007_per_series.csv"))
for lab, sub in (("6 variants", t[(t.group == "glycine_Bsu") & (t.set == "secondary")]),
                 ("7 incl. WT", t[t.group == "glycine_Bsu"])):
    for c in ("K-P1", "P1-P0", "H1-P1"):
        x = sub[c].to_numpy()
        se = x.std(ddof=1) / np.sqrt(len(x))
        tq = stats.t.ppf(0.95, len(x) - 1)
        print(f"{lab:<11} {c}: mean {x.mean():+.4f} SD {x.std(ddof=1):.4f}  90% t-CI [{x.mean() - tq * se:+.4f}, {x.mean() + tq * se:+.4f}]"
              f"  sign-test pos {int((x > 0).sum())}/{len(x)} p={stats.binomtest(int((x > 0).sum()), len(x)).pvalue:.3f}")

print("\n== Developer's pooled secondary K-P1 (pooled over 1142 profiles, blocks in length order across series)")
sec = s[(s.set == "secondary") & (s.group == "glycine_Bsu")]
pv = sec.pivot_table(index=["series", "length"], columns="predictor", values="spearman").reset_index()
d = (pv.K_kinetic - pv.P1_eq_footprint)
print("pooled mean", round(d.mean(), 4), "(this CI treats lengths across series as exchangeable; between-series SD ignored)")

print("\n== WT length windows: post hoc '120-180 nt' claim")
pw = s[(s.set == "primary") & (s.group == "glycine_Bsu")].pivot_table(index="length", columns="predictor", values="spearman")
dk = (pw.K_kinetic - pw.P1_eq_footprint)
print("K-P1 120-180:", round(dk[(dk.index >= 120) & (dk.index <= 180)].mean(), 4), " complement:",
      round(dk[(dk.index < 120) | (dk.index > 180)].mean(), 4))
best = max(((lo, lo + 60, dk[(dk.index >= lo) & (dk.index <= lo + 60)].mean()) for lo in range(44, 204, 2)), key=lambda x: x[2])
print("best 60-nt window by search:", best, "-> a reported window chosen after looking is the maximum of ~80 windows")

print("\n== Spearman of P1 at short lengths (L<=80): low signal")
print(pw.loc[pw.index <= 80, ["P0_eq_full", "P1_eq_footprint", "K_kinetic"]].mean().round(3).to_dict())
