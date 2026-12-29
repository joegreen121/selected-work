"""AUD-002 checks part 2 (Agent 09): K vs D1 (same state set), weighting sensitivity, Q2 with fixed baselines."""
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parents[2]
sc = pd.read_csv(ROOT / "experiments/E-004_cotrans_benchmark_v2/scores.csv")
sc = sc[sc["shift"] == 0]
W = sc.pivot_table(index=["set", "group", "construct", "series", "length"], columns="predictor", values="spearman").reset_index()
W["method"] = W.series.str.split("|").str[4]
rng = np.random.default_rng(3)
def boot(d, col, B=2000, block=30):
    bl = []
    for s, ds in d.sort_values("length").groupby("series"):
        v = ds[col].dropna().to_numpy(); bl.append([v[i:i+block] for i in range(0, len(v), block)])
    est = np.mean([np.concatenate(b).mean() for b in bl])
    bs = [np.mean([np.concatenate([b[i] for i in rng.integers(0, len(b), len(b))]).mean() for b in bl]) for _ in range(B)]
    return round(est, 3), tuple(np.round(np.percentile(bs, [2.5, 97.5]), 3))
P = W[W.set == "primary"].copy()
P["K_D1"] = P.K_kinetic - P.D1_states_boltzmann
P["K0_D1"] = P.K0_kinetic_dwell0 - P.D1_states_boltzmann
print("K − D1 (kinetic occupancy vs Boltzmann over the SAME state set), series-mean, block-bootstrap CI:")
for g, d in P.groupby("group"): print(f"  {g}: K−D1 {boot(d, 'K_D1')}   K0−D1 {boot(d, 'K0_D1')}")
print("\nProfile-weighted (pooled) vs series-weighted K − P1 and H1 − P1, excluding series with <10 profiles:")
P["dK"] = P.K_kinetic - P.P1_eq_footprint; P["dH"] = P.H1_macrostate - P.P1_eq_footprint
n = P.groupby("series").length.transform("size")
for g, d in P.groupby("group"):
    d2 = d[n.loc[d.index] >= 10]
    print(f"  {g}: pooled dK={d.dK.mean():+.3f} dH={d.dH.mean():+.3f} | series-mean(n>=10) dK={d2.groupby('series').dK.mean().mean():+.3f} "
          f"dH={d2.groupby('series').dH.mean().mean():+.3f}")
print("\nQ2 (method-matched pairs; same lengths only). Interaction = Δ_cotrans − Δ_control for three baseline choices:")
C = W[W.set == "control"]
pairs = {"CBAG4P": "CBAG4P", "ZTPRSW": "ZTPRSW", "SRPECLI": "SRPECLI"}
for con in pairs:
    a = P[P.construct == con].groupby("length").mean(numeric_only=True)
    b = C[C.construct == con].groupby("length").mean(numeric_only=True)
    L = a.index.intersection(b.index); a, b = a.loc[L], b.loc[L]
    for cand in ("K_kinetic", "H1_macrostate"):
        res = {}
        for base in ("P1_eq_footprint", "P0_eq_full", "best"):
            fa = a[["P0_eq_full", "P1_eq_footprint"]].max(axis=1) if base == "best" else a[base]
            fb = b[["P0_eq_full", "P1_eq_footprint"]].max(axis=1) if base == "best" else b[base]
            res[base] = round(((a[cand] - fa) - (b[cand] - fb)).mean(), 3)
        print(f"  {con} {cand}: n_len={len(L)}  raw {cand} cot−ctrl={(a[cand]-b[cand]).mean():+.3f}; "
              f"P1 cot−ctrl={(a.P1_eq_footprint-b.P1_eq_footprint).mean():+.3f}; P0 cot−ctrl={(a.P0_eq_full-b.P0_eq_full).mean():+.3f}; interaction by baseline {res}")
