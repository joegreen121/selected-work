"""AUD-008: independent recomputation of hold-out set B (E-012) contrasts from scores.csv.

Written by Agent 09 before reading reports/validation/E-012_holdout_setB_results.md.
Usage: .env\\python.exe agents/09_independent_scientific_audit/aud008_setB_recompute.py
Reads only experiments/E-012_holdout_spetseq/{scores.csv, eligibility.csv}. Writes nothing in the project except
this script's stdout (redirect to aud008_setB_recompute_output.txt).
"""
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
E = ROOT / "experiments" / "E-012_holdout_spetseq"
sc = pd.read_csv(E / "scores.csv")
el = pd.read_csv(E / "eligibility.csv")
full_len = el.set_index("transcript")["length"]
sc["full_len"] = sc.transcript.map(full_len)
sc["frac"] = sc.length / sc.full_len
F = 14
PRED = ["P0_eq_full", "P1_eq_footprint", "K_kinetic", "H1_macrostate", "Pmature_eq_fulllength"]
CONTRASTS = [("P1_eq_footprint", "P0_eq_full", "H-A P1-P0", (2.5, 97.5)),
             ("K_kinetic", "P1_eq_footprint", "H-B K-P1", (5, 95)),
             ("H1_macrostate", "P1_eq_footprint", "H1-P1", (2.5, 97.5)),
             ("P1_eq_footprint", "Pmature_eq_fulllength", "H-D1 P1-Pmature", (2.5, 97.5)),
             ("P0_eq_full", "Pmature_eq_fulllength", "P0-Pmature", (2.5, 97.5)),
             ("K_kinetic", "Pmature_eq_fulllength", "K-Pmature", (2.5, 97.5))]
B = 4000


def boot(d, levels, stat, seed=8):
    rng = np.random.default_rng(seed)
    d = np.asarray(d, float)
    d = d[~np.isnan(d)]
    if len(d) < 5:
        return np.nan, (np.nan, np.nan), len(d)
    f = np.mean if stat == "mean" else np.median
    bs = np.array([f(d[rng.integers(0, len(d), len(d))]) for _ in range(B)])
    return float(f(d)), tuple(np.percentile(bs, levels)), len(d)


def analyse(df, label, paired=True):
    """Paired per-intermediate differences (same positions), averaged within transcript, then bootstrap."""
    w = df.pivot_table(index=["transcript", "intermediate"], columns="predictor", values="spearman")
    print(f"\n=== {label}: {w.index.get_level_values(0).nunique()} transcripts, {len(w)} intermediates")
    tx = w.groupby(level=0).mean()
    print("  transcript-mean rho:", {c: round(tx[c].mean(), 4) for c in PRED if c in tx})
    for a, b, name, lv in CONTRASTS:
        if a not in w or b not in w:
            continue
        if paired:  # difference within intermediate first (only intermediates with both values), then tx mean
            d = (w[a] - w[b]).groupby(level=0).mean()
        else:
            d = tx[a] - tx[b]
        for stat in ("mean", "median"):
            est, ci, n = boot(d, lv, stat)
            print(f"  {name:18s} {stat:6s} {est:+.4f}  CI{int(lv[1]-lv[0])}% [{ci[0]:+.4f}, {ci[1]:+.4f}]  n={n}")


print("rows", len(sc), "transcripts", sc.transcript.nunique())
print("NaN spearman by predictor:", sc.groupby("predictor").spearman.apply(lambda s: int(s.isna().sum())).to_dict())
# 1) Replicate runner exactly (pivot mean per predictor, then difference of transcript means; mean; bootstrap)
analyse(sc, "ALL (runner-equivalent unpaired)", paired=False)
analyse(sc, "ALL (paired within intermediate)")

# 2) 3' end diagnostics: is the inferred L consistent with decile upper edges k/10 * full length?
u = sc.drop_duplicates(["transcript", "intermediate"]).copy()
u["edge"] = np.ceil(u.intermediate * u.full_len / 10)
u["L_minus_edge"] = u.length - u.edge
print("\nInferred 3' end L vs decile upper edge ceil(k*len/10):")
print(u.L_minus_edge.describe().round(2).to_string())
print("  share |L-edge|<=2:", round((u.L_minus_edge.abs() <= 2).mean(), 3),
      " share L==full_len:", round((u.length == u.full_len).mean(), 3))
print("  intermediates per decile k:", u.intermediate.value_counts().sort_index().to_dict())
print("  frac L/full_len quantiles:", u.frac.quantile([0, .1, .25, .5, .75, .9, 1]).round(3).to_dict())
print("  full_len of scored transcripts:", u.drop_duplicates("transcript").full_len.describe().round(1).to_dict())
print("  decile width (len/10) median nt:", float((u.drop_duplicates('transcript').full_len / 10).median()))

# 3) Sensitivity to intermediate length
for lab, mask in [("L <= 0.5 full", sc.frac <= 0.5), ("L <= 0.7 full", sc.frac <= 0.7),
                  ("L <= 0.9 full", sc.frac <= 0.9), ("L <= full-50 nt", sc.length <= sc.full_len - 50),
                  ("L > 0.9 full (last decile)", sc.frac > 0.9), ("deciles 1-5", sc.intermediate <= 5),
                  ("deciles 6-10", sc.intermediate >= 6)]:
    analyse(sc[mask], lab)

# 4) Per-decile paired P1-Pmature and P1-P0 (descriptive)
w = sc.pivot_table(index=["transcript", "intermediate"], columns="predictor", values="spearman").reset_index()
print("\nPer-decile mean paired differences (intermediate level, descriptive; not independent):")
for k, g in w.groupby("intermediate"):
    print(f"  k={k:2d} n={len(g):3d}  P1-P0 {np.nanmean(g.P1_eq_footprint - g.P0_eq_full):+.3f}  "
          f"P1-Pm {np.nanmean(g.P1_eq_footprint - g.Pmature_eq_fulllength):+.3f}  "
          f"P0-Pm {np.nanmean(g.P0_eq_full - g.Pmature_eq_fulllength):+.3f}  "
          f"K-P1 {np.nanmean(g.K_kinetic - g.P1_eq_footprint):+.3f}  "
          f"Pm {np.nanmean(g.Pmature_eq_fulllength):.3f}")

# 5) Leave-out of positions near the inferred end is not possible from scores.csv (per-position data absent).
# 6) Transcripts with >= 3 scored intermediates after the m>=15 filter
cnt = u.groupby("transcript").size()
print("\nscored intermediates per transcript:", cnt.describe().round(2).to_dict(), " <3:", int((cnt < 3).sum()))
print("n_pos per intermediate:", u.n_pos.describe().round(1).to_dict())
