"""AUD-002 independent checks on experiments/E-004_cotrans_benchmark_v2/scores.csv (Agent 09).
Run: .env\python.exe agents/09_independent_scientific_audit/aud002_scores_checks.py
Read-only on project data."""
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parents[2]
E = ROOT / "experiments" / "E-004_cotrans_benchmark_v2"
sc = pd.read_csv(E / "scores.csv")
nc = pd.read_csv(E / "noise_ceiling.csv")
rng = np.random.default_rng(9)
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 30)

def method(s):
    return s.split("|")[4]
sc["method"] = sc.series.map(method)

def wide(df, metric="spearman"):
    return df.pivot_table(index=["set", "group", "series", "method", "length"], columns="predictor", values=metric)

def grp_mean(d, col):  # mean of series means within group
    return d.groupby(["group", "series"])[col].mean().groupby("group").mean()

def boot_group(d, col, B=2000, block=30):
    out = {}
    for g, dg in d.groupby("group"):
        bl = []
        for s, ds in dg.sort_values("length").groupby("series"):
            v = ds[col].dropna().to_numpy(); bl.append([v[i:i+block] for i in range(0, len(v), block)])
        bs = [np.mean([np.concatenate([b[i] for i in rng.integers(0, len(b), len(b))]).mean() for b in bl]) for _ in range(B)]
        out[g] = (np.mean([np.concatenate(b).mean() for b in bl]), *np.percentile(bs, [2.5, 97.5]))
    return pd.DataFrame(out, index=["est", "lo", "hi"]).T.round(3)

for metric in ("spearman", "auroc"):
  for shift in (0, 1):
    s = sc[sc["shift"] == shift]
    W = wide(s, metric).reset_index()
    prim = W[W.set == "primary"].copy()
    if prim.empty: continue
    print(f"\n==== {metric} shift {shift}: group means (mean of series means), primary ====")
    preds = [c for c in ["P0_eq_full", "P1_eq_footprint", "P4_mfe_footprint", "K_kinetic", "K0_kinetic_dwell0",
                         "D1_states_boltzmann", "H1_macrostate", "P3_drtransformer"] if c in prim]
    print(pd.DataFrame({p: grp_mean(prim, p) for p in preds}).round(3))
    if (metric, shift) != ("spearman", 0): continue
    prim["best_eq"] = prim[["P0_eq_full", "P1_eq_footprint"]].max(axis=1)
    prim["oracle_gain"] = prim.best_eq - prim.P1_eq_footprint
    print("\nOracle advantage of per-profile max(P0,P1) over P1 alone (group means):"); print(grp_mean(prim, "oracle_gain").round(3))
    print("fraction of profiles where P0 > P1:", prim.groupby("group").apply(lambda g: (g.P0_eq_full > g.P1_eq_footprint).mean()).round(2).to_dict())
    for cand in ["K_kinetic", "H1_macrostate", "D1_states_boltzmann", "K0_kinetic_dwell0", "P4_mfe_footprint"]:
        for base in ["P1_eq_footprint", "P0_eq_full", "best_eq"]:
            prim["d"] = prim[cand] - prim[base]
            print(f"\nΔ {cand} − {base} (block bootstrap 95% CI):"); print(boot_group(prim.dropna(subset=["d"]), "d").to_string())
    # resolution confound: K vs D1 vs P4
    for a, b in [("K_kinetic", "D1_states_boltzmann"), ("K_kinetic", "P4_mfe_footprint"), ("H1_macrostate", "P1_eq_footprint"),
                 ("K_kinetic", "K0_kinetic_dwell0")]:
        x = prim.dropna(subset=[a, b])
        print(f"\nper-profile score corr {a} vs {b}: r={np.corrcoef(x[a], x[b])[0,1]:.3f}; mean |diff|={np.mean(abs(x[a]-x[b])):.3f}; mean diff={np.mean(x[a]-x[b]):+.3f}")
    # by method within group
    print("\nK − P1 and H1 − P1 by method:")
    prim["dK"] = prim.K_kinetic - prim.P1_eq_footprint; prim["dH"] = prim.H1_macrostate - prim.P1_eq_footprint
    prim["dD"] = prim.D1_states_boltzmann - prim.P1_eq_footprint; prim["dM"] = prim.P4_mfe_footprint - prim.P1_eq_footprint
    print(prim.groupby(["group", "method"])[["dK", "dH", "dD", "dM"]].mean().round(3))
    # length dependence (window size)
    prim["lbin"] = pd.cut(prim.length, [0, 50, 80, 120, 200, 1000])
    print("\nΔ vs P1 by transcript-length bin (all primary pooled, profile means):")
    print(prim.groupby(["group", "lbin"], observed=True)[["dK", "dH", "dD", "dM", "P1_eq_footprint"]].mean().round(3))
    # Q2
    ctrl = W[W.set == "control"].copy()
    ctrl["dK"] = ctrl.K_kinetic - ctrl.P1_eq_footprint; ctrl["dH"] = ctrl.H1_macrostate - ctrl.P1_eq_footprint
    ctrl["P0mP1"] = ctrl.P0_eq_full - ctrl.P1_eq_footprint; prim["P0mP1"] = prim.P0_eq_full - prim.P1_eq_footprint
    print("\nQ2 descriptive: abs scores and Δ by set/group/method")
    both = pd.concat([prim, ctrl])
    print(both.groupby(["group", "method", "set"])[["P0_eq_full", "P1_eq_footprint", "K_kinetic", "H1_macrostate", "dK", "dH", "P0mP1"]].mean().round(3))
# noise ceiling
print("\nNoise ceiling (split-half Spearman, mean by group/set):"); print(nc.groupby(["set", "group"]).split_half_spearman.agg(["mean", "count"]).round(3))
# replicates & n_pos
p0 = sc[(sc["shift"] == 0) & (sc.predictor == "P1_eq_footprint")]
print("\nreplicates per profile by group/set:"); print(p0.groupby(["set", "group"]).n_replicates.agg(["min", "max", "mean"]))
print("\nprofiles per series (primary, P1):"); print(p0[p0.set == "primary"].groupby(["group", "series"]).size().to_string())
